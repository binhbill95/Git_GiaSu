"""Blog post storage and rendering backed by the shared memory.db."""

import html
import re
import sqlite3
import unicodedata
import uuid
from datetime import UTC, datetime

import markdown

from . import memory

POST_STATUSES = {"draft", "published"}
MAX_TITLE_LENGTH = 200
MAX_SUMMARY_LENGTH = 500
MAX_CONTENT_LENGTH = 200_000
MAX_SLUG_LENGTH = 200
_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _connect() -> sqlite3.Connection:
    memory.DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(memory.DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=10000")
    return conn


def init_db() -> None:
    conn = _connect()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS blog_posts (
              id TEXT PRIMARY KEY,
              slug TEXT NOT NULL UNIQUE,
              title TEXT NOT NULL,
              summary TEXT NOT NULL DEFAULT '',
              content TEXT NOT NULL,
              status TEXT NOT NULL CHECK(status IN ('draft', 'published')),
              author_account_id TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              published_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_blog_posts_status
              ON blog_posts(status, published_at);
            CREATE INDEX IF NOT EXISTS idx_blog_posts_author
              ON blog_posts(author_account_id);
            """
        )
        conn.commit()
    finally:
        conn.close()


def _now() -> str:
    return datetime.now(UTC).isoformat()


def slugify(value: str) -> str:
    text = value.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text[:MAX_SLUG_LENGTH].strip("-")


def _clean_title(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("Title is required.")
    title = value.strip()
    if not title:
        raise ValueError("Title is required.")
    if len(title) > MAX_TITLE_LENGTH:
        raise ValueError(f"Title must be {MAX_TITLE_LENGTH} characters or fewer.")
    return title


def _clean_summary(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Summary must be text.")
    summary = value.strip()
    if len(summary) > MAX_SUMMARY_LENGTH:
        raise ValueError(f"Summary must be {MAX_SUMMARY_LENGTH} characters or fewer.")
    return summary


def _clean_content(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Content must be text.")
    if len(value) > MAX_CONTENT_LENGTH:
        raise ValueError(f"Content must be {MAX_CONTENT_LENGTH} characters or fewer.")
    return value


def _clean_status(value: object) -> str:
    if not isinstance(value, str) or value not in POST_STATUSES:
        raise ValueError("Status must be draft or published.")
    return value


def _clean_slug(value: str) -> str:
    slug = slugify(value)
    if not slug or not _SLUG_RE.fullmatch(slug):
        raise ValueError("Slug must contain letters, numbers, or hyphens.")
    return slug


def _slug_taken(conn: sqlite3.Connection, slug: str, exclude_id: str | None = None) -> bool:
    row = conn.execute(
        "SELECT id FROM blog_posts WHERE slug=?", (slug,)
    ).fetchone()
    return row is not None and row["id"] != exclude_id


def _unique_slug(conn: sqlite3.Connection, base: str, exclude_id: str | None = None) -> str:
    candidate = base
    suffix = 2
    while _slug_taken(conn, candidate, exclude_id):
        candidate = f"{base}-{suffix}"
        suffix += 1
    return candidate


def _row_to_post(row: sqlite3.Row) -> dict:
    return dict(row)


def list_posts(
    status: str | None = None,
    author_account_id: str | None = None,
    order: str = "updated",
) -> list[dict]:
    clauses = []
    params = []
    if status is not None:
        clauses.append("p.status=?")
        params.append(status)
    if author_account_id is not None:
        clauses.append("p.author_account_id=?")
        params.append(author_account_id)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_sql = (
        "p.published_at DESC, p.updated_at DESC"
        if order == "published"
        else "p.updated_at DESC"
    )
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT p.*, a.username AS author_username, "
            "a.display_name AS author_display_name "
            "FROM blog_posts p JOIN accounts a ON a.id=p.author_account_id "
            f"{where} ORDER BY {order_sql}",
            params,
        ).fetchall()
        return [_row_to_post(row) for row in rows]
    finally:
        conn.close()


def get_post(post_id: str) -> dict | None:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT p.*, a.username AS author_username, "
            "a.display_name AS author_display_name "
            "FROM blog_posts p JOIN accounts a ON a.id=p.author_account_id "
            "WHERE p.id=?",
            (post_id,),
        ).fetchone()
        return _row_to_post(row) if row else None
    finally:
        conn.close()


def get_post_by_slug(slug: str, published_only: bool = True) -> dict | None:
    conn = _connect()
    try:
        query = (
            "SELECT p.*, a.username AS author_username, "
            "a.display_name AS author_display_name "
            "FROM blog_posts p JOIN accounts a ON a.id=p.author_account_id "
            "WHERE p.slug=?"
        )
        params = [slug]
        if published_only:
            query += " AND p.status='published'"
        row = conn.execute(query, params).fetchone()
        return _row_to_post(row) if row else None
    finally:
        conn.close()


def create_post(
    author_account_id: str,
    title: str,
    summary: str = "",
    content: str = "",
    slug: str = "",
    status: str = "draft",
) -> dict:
    title = _clean_title(title)
    summary = _clean_summary(summary)
    content = _clean_content(content)
    status = _clean_status(status)
    if status == "published" and not content.strip():
        raise ValueError("Content is required before publishing.")

    now = _now()
    post_id = uuid.uuid4().hex
    conn = _connect()
    try:
        if slug.strip():
            final_slug = _clean_slug(slug)
            if _slug_taken(conn, final_slug):
                raise ValueError("Slug is already in use.")
        else:
            final_slug = _unique_slug(conn, slugify(title) or "post")
        conn.execute(
            "INSERT INTO blog_posts"
            "(id, slug, title, summary, content, status, author_account_id, "
            "created_at, updated_at, published_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                post_id,
                final_slug,
                title,
                summary,
                content,
                status,
                author_account_id,
                now,
                now,
                now if status == "published" else None,
            ),
        )
        conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("Slug is already in use.") from exc
    finally:
        conn.close()
    return get_post(post_id)


def update_post(post_id: str, fields: dict) -> dict | None:
    existing = get_post(post_id)
    if existing is None:
        return None

    title = _clean_title(fields.get("title", existing["title"]))
    summary = _clean_summary(fields.get("summary", existing["summary"]))
    content = _clean_content(fields.get("content", existing["content"]))
    status = _clean_status(fields.get("status", existing["status"]))
    if status == "published" and not content.strip():
        raise ValueError("Content is required before publishing.")

    conn = _connect()
    try:
        if "slug" in fields:
            raw_slug = fields.get("slug")
            if not isinstance(raw_slug, str):
                raise ValueError("Slug must be text.")
            if raw_slug.strip():
                final_slug = _clean_slug(raw_slug)
                if _slug_taken(conn, final_slug, exclude_id=post_id):
                    raise ValueError("Slug is already in use.")
            else:
                final_slug = _unique_slug(conn, slugify(title) or "post", exclude_id=post_id)
        else:
            final_slug = existing["slug"]

        published_at = existing["published_at"]
        if status == "published" and not published_at:
            published_at = _now()
        elif status == "draft":
            published_at = None

        conn.execute(
            "UPDATE blog_posts SET slug=?, title=?, summary=?, content=?, status=?, "
            "updated_at=?, published_at=? WHERE id=?",
            (
                final_slug,
                title,
                summary,
                content,
                status,
                _now(),
                published_at,
                post_id,
            ),
        )
        conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("Slug is already in use.") from exc
    finally:
        conn.close()
    return get_post(post_id)


def delete_post(post_id: str) -> bool:
    conn = _connect()
    try:
        cursor = conn.execute("DELETE FROM blog_posts WHERE id=?", (post_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def render_markdown(content: str) -> str:
    escaped = html.escape(content or "", quote=False)
    return markdown.markdown(escaped, extensions=["extra", "sane_lists"])
