"""Local account authentication and authorization backed by memory.db."""

import base64
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse

from .constants import DATA_DIR
from .memory import DB_FILE as MEMORY_DB_FILE
from .profiles_store import load_profiles

DB_FILE = MEMORY_DB_FILE
SESSION_COOKIE = "tutorflow_session"
SESSION_SECONDS = 12 * 60 * 60
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
_SCRYPT_N = 1 << 15
_SCRYPT_R = 8
_SCRYPT_P = 1
_USERNAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,63}$")
_LOGIN_LIMIT = 10
_LOGIN_WINDOW_SECONDS = 15 * 60
ACCOUNT_ROLES = ("admin", "learner", "editor")
SELF_SERVICE_ROLES = ("learner", "editor")
_ACCOUNTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS accounts (
  id TEXT PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  display_name TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('admin', 'learner', 'editor')),
  active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0, 1)),
  created_at TEXT NOT NULL
);
"""


@dataclass(frozen=True)
class AuthenticatedAccount:
    id: str
    username: str
    display_name: str
    role: str


def _connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=10000")
    return conn


def _migrate_account_role_check(conn: sqlite3.Connection) -> None:
    """Rebuild accounts when an older DB still restricts roles to admin/learner."""
    row = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='accounts'"
    ).fetchone()
    if row is None or "editor" in (row["sql"] or ""):
        return

    conn.commit()
    conn.execute("PRAGMA foreign_keys=OFF")
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DROP TABLE IF EXISTS accounts_migrated")
        conn.execute(
            _ACCOUNTS_TABLE_SQL.replace(
                "CREATE TABLE IF NOT EXISTS accounts",
                "CREATE TABLE accounts_migrated",
                1,
            )
        )
        conn.execute(
            "INSERT INTO accounts_migrated"
            "(id, username, display_name, password_hash, role, active, created_at) "
            "SELECT id, username, display_name, password_hash, role, active, created_at "
            "FROM accounts"
        )
        conn.execute("DROP TABLE accounts")
        conn.execute("ALTER TABLE accounts_migrated RENAME TO accounts")
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError("Account role migration left foreign-key violations.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.execute("PRAGMA foreign_keys=ON")


def init_db() -> None:
    """Create auth tables without altering or replacing legacy learning data."""
    conn = _connect()
    try:
        conn.executescript(
            f"""
            CREATE TABLE IF NOT EXISTS auth_schema_migrations (
              version INTEGER PRIMARY KEY,
              applied_at TEXT NOT NULL
            );
            {_ACCOUNTS_TABLE_SQL}
            CREATE TABLE IF NOT EXISTS account_profiles (
              account_id TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
              profile_id TEXT NOT NULL,
              created_at TEXT NOT NULL,
              PRIMARY KEY(account_id, profile_id),
              UNIQUE(profile_id)
            );
            CREATE INDEX IF NOT EXISTS idx_account_profiles_profile
              ON account_profiles(profile_id);
            CREATE TABLE IF NOT EXISTS auth_sessions (
              token_hash TEXT PRIMARY KEY,
              account_id TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
              expires_at INTEGER NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_auth_sessions_expiry ON auth_sessions(expires_at);
            CREATE TABLE IF NOT EXISTS auth_login_attempts (
              username TEXT NOT NULL,
              client_host TEXT NOT NULL,
              attempts INTEGER NOT NULL,
              window_started_at INTEGER NOT NULL,
              PRIMARY KEY(username, client_host)
            );
            """
        )
        _migrate_account_role_check(conn)
        now = datetime.now(UTC).isoformat()
        conn.execute(
            "INSERT OR IGNORE INTO auth_schema_migrations(version, applied_at) VALUES(1, ?)",
            (now,),
        )
        conn.execute(
            "INSERT OR IGNORE INTO auth_schema_migrations(version, applied_at) VALUES(2, ?)",
            (now,),
        )
        conn.commit()
    finally:
        conn.close()


def normalize_username(username: str) -> str:
    value = username.strip()
    if not _USERNAME_RE.fullmatch(value):
        raise ValueError("Username must be 3-64 characters using letters, numbers, '.', '_' or '-'.")
    return value.casefold()


def validate_password(password: str) -> None:
    if not isinstance(password, str) or not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        raise ValueError(f"Password must be {PASSWORD_MIN_LENGTH}-{PASSWORD_MAX_LENGTH} characters.")


def _hash_password(password: str) -> str:
    validate_password(password)
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=64,
        maxmem=64 * 1024 * 1024,
    )
    return "scrypt${}${}${}${}${}".format(
        _SCRYPT_N,
        _SCRYPT_R,
        _SCRYPT_P,
        base64.urlsafe_b64encode(salt).decode("ascii"),
        base64.urlsafe_b64encode(digest).decode("ascii"),
    )


def _verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, n, r, p, salt_text, expected_text = encoded.split("$")
        if (algorithm, int(n), int(r), int(p)) != ("scrypt", _SCRYPT_N, _SCRYPT_R, _SCRYPT_P):
            return False
        salt = base64.urlsafe_b64decode(salt_text)
        expected = base64.urlsafe_b64decode(expected_text)
        actual = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=_SCRYPT_N,
            r=_SCRYPT_R,
            p=_SCRYPT_P,
            dklen=len(expected),
            maxmem=64 * 1024 * 1024,
        )
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, UnicodeEncodeError):
        return False


def _account_from_row(row: sqlite3.Row) -> AuthenticatedAccount:
    return AuthenticatedAccount(row["id"], row["username"], row["display_name"], row["role"])


def account_count(role: str | None = None) -> int:
    conn = _connect()
    try:
        if role is None:
            row = conn.execute("SELECT COUNT(*) AS count FROM accounts").fetchone()
        else:
            row = conn.execute("SELECT COUNT(*) AS count FROM accounts WHERE role=?", (role,)).fetchone()
        return row["count"]
    finally:
        conn.close()


def bootstrap_admin(username: str, display_name: str, password: str) -> AuthenticatedAccount:
    """Create the sole first admin and adopt existing local profiles."""
    normalized = normalize_username(username)
    validate_password(password)
    display_name = display_name.strip()
    if not display_name:
        raise ValueError("Display name is required.")
    account_id = secrets.token_hex(16)
    now = datetime.now(UTC).isoformat()
    password_hash = _hash_password(password)
    conn = _connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        if conn.execute("SELECT 1 FROM accounts LIMIT 1").fetchone():
            raise ValueError("Accounts already exist; first-admin bootstrap is no longer available.")
        conn.execute(
            "INSERT INTO accounts(id, username, display_name, password_hash, role, created_at) "
            "VALUES (?, ?, ?, ?, 'admin', ?)",
            (account_id, normalized, display_name, password_hash, now),
        )
        for profile in load_profiles():
            profile_id = profile.get("id")
            if profile_id:
                conn.execute(
                    "INSERT OR IGNORE INTO account_profiles(account_id, profile_id, created_at) VALUES (?, ?, ?)",
                    (account_id, profile_id, now),
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return AuthenticatedAccount(account_id, normalized, display_name, "admin")


def create_account(
    username: str,
    display_name: str,
    password: str,
    role: str = "learner",
) -> AuthenticatedAccount:
    if role not in SELF_SERVICE_ROLES:
        raise ValueError("Role must be learner or editor.")
    normalized = normalize_username(username)
    validate_password(password)
    display_name = display_name.strip()
    if not display_name:
        raise ValueError("Display name is required.")
    account = AuthenticatedAccount(secrets.token_hex(16), normalized, display_name, role)
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO accounts(id, username, display_name, password_hash, role, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                account.id,
                normalized,
                display_name,
                _hash_password(password),
                role,
                datetime.now(UTC).isoformat(),
            ),
        )
        conn.commit()
    except sqlite3.IntegrityError as exc:
        if "accounts.username" in str(exc):
            raise ValueError("That username is already in use.") from exc
        raise
    finally:
        conn.close()
    return account


def create_learner_account(username: str, display_name: str, password: str) -> AuthenticatedAccount:
    return create_account(username, display_name, password, "learner")


def create_editor_account(username: str, display_name: str, password: str) -> AuthenticatedAccount:
    return create_account(username, display_name, password, "editor")


def delete_account(account_id: str) -> None:
    conn = _connect()
    try:
        conn.execute("DELETE FROM accounts WHERE id=?", (account_id,))
        conn.commit()
    finally:
        conn.close()


def link_profile(account_id: str, profile_id: str) -> None:
    conn = _connect()
    try:
        conn.execute(
            "INSERT OR IGNORE INTO account_profiles(account_id, profile_id, created_at) VALUES (?, ?, ?)",
            (account_id, profile_id, datetime.now(UTC).isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def account_owns_profile(account_id: str, profile_id: str) -> bool:
    conn = _connect()
    try:
        return (
            conn.execute(
                "SELECT 1 FROM account_profiles WHERE account_id=? AND profile_id=?",
                (account_id, profile_id),
            ).fetchone()
            is not None
        )
    finally:
        conn.close()


def owner_account_for_profile(profile_id: str) -> tuple[str, str] | None:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT ap.account_id, a.role FROM account_profiles ap "
            "JOIN accounts a ON a.id=ap.account_id WHERE ap.profile_id=?",
            (profile_id,),
        ).fetchone()
        return (row["account_id"], row["role"]) if row else None
    finally:
        conn.close()


def unlink_profile(profile_id: str) -> None:
    conn = _connect()
    try:
        conn.execute("DELETE FROM account_profiles WHERE profile_id=?", (profile_id,))
        conn.commit()
    finally:
        conn.close()


def account_profiles(account_id: str) -> list[str]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT profile_id FROM account_profiles WHERE account_id=? ORDER BY created_at, profile_id",
            (account_id,),
        ).fetchall()
        return [row["profile_id"] for row in rows]
    finally:
        conn.close()


def list_accounts() -> list[dict]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT id, username, display_name, role, active, created_at FROM accounts ORDER BY created_at, username"
        ).fetchall()
        result = []
        profiles = {profile.get("id"): profile for profile in load_profiles() if profile.get("id")}
        for row in rows:
            linked = conn.execute(
                "SELECT profile_id FROM account_profiles WHERE account_id=? ORDER BY profile_id",
                (row["id"],),
            ).fetchall()
            result.append(
                {
                    "id": row["id"],
                    "username": row["username"],
                    "display_name": row["display_name"],
                    "role": row["role"],
                    "active": bool(row["active"]),
                    "created_at": row["created_at"],
                    "profiles": [
                        {"id": item["profile_id"], "name": profiles.get(item["profile_id"], {}).get("name", "Unknown")}
                        for item in linked
                    ],
                }
            )
        return result
    finally:
        conn.close()


def reset_learner_password(account_id: str, password: str) -> None:
    password_hash = _hash_password(password)
    conn = _connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT role FROM accounts WHERE id=?", (account_id,)).fetchone()
        if row is None:
            raise LookupError("Account not found.")
        if row["role"] not in SELF_SERVICE_ROLES:
            raise ValueError("Only learner and editor passwords can be reset here.")
        conn.execute("UPDATE accounts SET password_hash=? WHERE id=?", (password_hash, account_id))
        conn.execute("DELETE FROM auth_sessions WHERE account_id=?", (account_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def change_password(account_id: str, current_password: str, new_password: str) -> bool:
    validate_password(new_password)
    if len(current_password) > PASSWORD_MAX_LENGTH:
        return False
    conn = _connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT password_hash FROM accounts WHERE id=? AND active=1", (account_id,)).fetchone()
        if row is None or not _verify_password(current_password, row["password_hash"]):
            conn.rollback()
            return False
        new_hash = _hash_password(new_password)
        conn.execute("UPDATE accounts SET password_hash=? WHERE id=?", (new_hash, account_id))
        conn.execute("DELETE FROM auth_sessions WHERE account_id=?", (account_id,))
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _login_rate_limited(username: str, client_host: str) -> bool:
    now = int(time.time())
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT attempts, window_started_at FROM auth_login_attempts WHERE username=? AND client_host=?",
            (username, client_host),
        ).fetchone()
        if row is None or now - row["window_started_at"] >= _LOGIN_WINDOW_SECONDS:
            conn.execute(
                "INSERT OR REPLACE INTO auth_login_attempts(username, client_host, attempts, window_started_at) "
                "VALUES (?, ?, 0, ?)",
                (username, client_host, now),
            )
            conn.commit()
            return False
        return row["attempts"] >= _LOGIN_LIMIT
    finally:
        conn.close()


def _record_login_failure(username: str, client_host: str) -> None:
    now = int(time.time())
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO auth_login_attempts(username, client_host, attempts, window_started_at) VALUES (?, ?, 1, ?) "
            "ON CONFLICT(username, client_host) DO UPDATE SET "
            "attempts=CASE WHEN ? - window_started_at >= ? THEN 1 ELSE attempts + 1 END, "
            "window_started_at=CASE WHEN ? - window_started_at >= ? THEN ? ELSE window_started_at END",
            (username, client_host, now, now, _LOGIN_WINDOW_SECONDS, now, _LOGIN_WINDOW_SECONDS, now),
        )
        conn.commit()
    finally:
        conn.close()


def authenticate(username: str, password: str, client_host: str) -> AuthenticatedAccount | None:
    normalized = username.strip().casefold()[:64]
    if _login_rate_limited(normalized, client_host):
        return None
    conn = _connect()
    try:
        row = conn.execute("SELECT * FROM accounts WHERE username=?", (normalized,)).fetchone()
    finally:
        conn.close()
    valid = _verify_password(password, row["password_hash"]) if row else False
    if row is None:
        # Keep the no-such-user path close to a real password check in cost.
        hashlib.scrypt(
            password.encode("utf-8"),
            salt=b"tutorflow-auth-dummy",
            n=_SCRYPT_N,
            r=_SCRYPT_R,
            p=_SCRYPT_P,
            dklen=64,
            maxmem=64 * 1024 * 1024,
        )
    if not valid or not row["active"]:
        _record_login_failure(normalized, client_host)
        return None
    conn = _connect()
    try:
        conn.execute("DELETE FROM auth_login_attempts WHERE username=? AND client_host=?", (normalized, client_host))
        conn.commit()
    finally:
        conn.close()
    return _account_from_row(row)


def create_session(account_id: str) -> str:
    token = secrets.token_urlsafe(32)
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO auth_sessions(token_hash, account_id, expires_at, created_at) VALUES (?, ?, ?, ?)",
            (
                hashlib.sha256(token.encode("ascii")).hexdigest(),
                account_id,
                int(time.time()) + SESSION_SECONDS,
                datetime.now(UTC).isoformat(),
            ),
        )
        conn.commit()
    finally:
        conn.close()
    return token


def get_session_account(token: str | None) -> AuthenticatedAccount | None:
    if not token or len(token) > 256:
        return None
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    now = int(time.time())
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT a.id, a.username, a.display_name, a.role "
            "FROM auth_sessions s JOIN accounts a ON a.id=s.account_id "
            "WHERE s.token_hash=? AND s.expires_at>? AND a.active=1",
            (token_hash, now),
        ).fetchone()
        if row is None:
            conn.execute("DELETE FROM auth_sessions WHERE token_hash=? OR expires_at<=?", (token_hash, now))
            conn.commit()
            return None
        return _account_from_row(row)
    finally:
        conn.close()


def revoke_session(token: str | None) -> None:
    if not token:
        return
    conn = _connect()
    try:
        conn.execute("DELETE FROM auth_sessions WHERE token_hash=?", (hashlib.sha256(token.encode("utf-8")).hexdigest(),))
        conn.commit()
    finally:
        conn.close()


def same_origin(request: Request) -> bool:
    origin = request.headers.get("origin")
    if not origin:
        return True
    return hmac.compare_digest(origin.rstrip("/"), f"{request.url.scheme}://{request.headers.get('host', '')}".rstrip("/"))


def _profile_id_from_api_path(path: str) -> str | None:
    match = re.match(r"^/api/profiles/([^/]+)(?:/|$)", path)
    if match and match.group(1) not in {"import"}:
        return match.group(1)
    return None


_PROTECTED_PAGES = {
    "/learn",
    "/get-started",
    "/avatar-select",
    "/profiles",
    "/handsfree-setup",
    "/quiz-mode",
    "/game-test-scene",
    "/game-test-room-inspect",
    "/admin/accounts",
    "/blog/manage",
}
_PUBLIC_PAGES = {"/landing", "/support", "/whats-new"}
_PUBLIC_API_GETS = {"/api/support"}


def safe_login_destination(value: str | None) -> str | None:
    if not value:
        return None
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or parsed.fragment or parsed.path not in _PROTECTED_PAGES:
        return None
    return value


async def auth_middleware(request: Request, call_next):
    path = request.url.path
    if path == "/login":
        account = get_session_account(request.cookies.get(SESSION_COOKIE))
        if account:
            destination = safe_login_destination(request.query_params.get("next"))
            return RedirectResponse(destination or "/landing", status_code=303)
        return await call_next(request)

    account = None
    public_api_read = path in _PUBLIC_API_GETS and request.method in {"GET", "HEAD", "OPTIONS"}
    if public_api_read:
        account = get_session_account(request.cookies.get(SESSION_COOKIE))
        if account:
            request.state.auth_account = account
    elif (
        path.startswith("/api/")
        and path not in {"/api/auth/login", "/api/auth/status"}
    ):
        if request.method not in {"GET", "HEAD", "OPTIONS"} and not same_origin(request):
            return JSONResponse({"detail": "Cross-origin request rejected."}, status_code=403)
        account = get_session_account(request.cookies.get(SESSION_COOKIE))
        if account is None:
            return JSONResponse({"detail": "Authentication required."}, status_code=401)
        request.state.auth_account = account
        if path.startswith("/api/admin/") and account.role != "admin":
            return JSONResponse({"detail": "Administrator access required."}, status_code=403)
        if path.startswith("/api/blog/") and account.role not in {"admin", "editor"}:
            return JSONResponse({"detail": "Blog editor access required."}, status_code=403)
        if path in {
            "/api/open-data-folder",
            "/api/open-backups-folder",
            "/api/update-app",
            "/api/update-assets",
            "/api/update-marketing-assets",
            "/api/restart-app",
        } and account.role != "admin":
            return JSONResponse({"detail": "Administrator access required."}, status_code=403)
        profile_id = _profile_id_from_api_path(path)
        if profile_id and account.role != "admin" and not account_owns_profile(account.id, profile_id):
            return JSONResponse({"detail": "Profile not found."}, status_code=404)
        if (
            path == "/api/profiles/import"
            or (profile_id and request.method == "DELETE")
        ) and account.role != "admin":
            if not (profile_id and request.method == "DELETE" and account_owns_profile(account.id, profile_id)):
                return JSONResponse({"detail": "Administrator access required."}, status_code=403)
        if path == "/api/support" and request.method == "PUT" and account.role != "admin":
            return JSONResponse({"detail": "Administrator access required."}, status_code=403)
    elif path in _PROTECTED_PAGES:
        account = get_session_account(request.cookies.get(SESSION_COOKIE))
        if account is None:
            from urllib.parse import urlencode

            destination = path + (f"?{request.url.query}" if request.url.query else "")
            return RedirectResponse(f"/login?{urlencode({'next': destination})}", status_code=303)
        request.state.auth_account = account
        if path == "/admin/accounts" and account.role != "admin":
            return RedirectResponse("/landing", status_code=303)
        if path == "/blog/manage" and account.role not in {"admin", "editor"}:
            return RedirectResponse("/blog", status_code=303)

    response = await call_next(request)
    if path.startswith("/api/") or path in _PROTECTED_PAGES or path in _PUBLIC_PAGES or path == "/login":
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
    return response


def origin_matches_websocket(websocket) -> bool:
    origin = websocket.headers.get("origin")
    if not origin:
        return False
    scheme = {"ws": "http", "wss": "https"}.get(websocket.url.scheme, websocket.url.scheme)
    return hmac.compare_digest(
        origin.rstrip("/"),
        f"{scheme}://{websocket.headers.get('host', '')}".rstrip("/"),
    )


def public_account(account: AuthenticatedAccount) -> dict:
    return {
        "id": account.id,
        "username": account.username,
        "display_name": account.display_name,
        "role": account.role,
    }


def profile_ids_for_account(account: AuthenticatedAccount) -> list[str]:
    if account.role == "admin":
        return [p["id"] for p in load_profiles() if p.get("id")]
    return account_profiles(account.id)


def session_expiry() -> int:
    return int(time.time()) + SESSION_SECONDS
