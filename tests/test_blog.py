import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from thirtytutors import auth, routes_api, routes_auth, routes_blog, routes_pages

pytestmark = pytest.mark.integration


@pytest.fixture
def blog_app(isolated_data_dir):
    app = FastAPI()
    app.middleware("http")(auth.auth_middleware)
    app.include_router(routes_pages.router)
    app.include_router(routes_api.router)
    app.include_router(routes_auth.router)
    app.include_router(routes_blog.router)
    return app


def client_for(app, account):
    client = TestClient(app)
    client.cookies.set(auth.SESSION_COOKIE, auth.create_session(account.id))
    return client


@pytest.fixture
def admin_client(blog_app):
    admin = auth.bootstrap_admin("admin", "Site Admin", "a secure admin pass")
    return client_for(blog_app, admin)


@pytest.fixture
def editor_client(blog_app):
    auth.bootstrap_admin("admin", "Site Admin", "a secure admin pass")
    editor = auth.create_editor_account("writer", "Blog Writer", "a secure editor pass")
    return client_for(blog_app, editor)


def test_editor_publishes_post_and_public_pages_render_it(editor_client):
    response = editor_client.post(
        "/api/blog/posts",
        json={
            "title": "Học nói mỗi ngày",
            "summary": "Một thói quen nhỏ.",
            "content": "# Xin chào\n\nNội dung **đậm**.",
            "status": "published",
        },
    )
    assert response.status_code == 200
    post = response.json()["post"]
    assert post["slug"] == "hoc-noi-moi-ngay"
    assert post["status"] == "published"
    assert post["published_at"]

    listing = editor_client.get("/blog")
    assert listing.status_code == 200
    assert "Học nói mỗi ngày" in listing.text

    detail = editor_client.get("/blog/hoc-noi-moi-ngay")
    assert detail.status_code == 200
    assert "<h1>Xin chào</h1>" in detail.text
    assert "<strong>đậm</strong>" in detail.text


def test_learner_cannot_author_blog(blog_app):
    auth.bootstrap_admin("admin", "Site Admin", "a secure admin pass")
    learner = auth.create_learner_account("student", "Student", "a secure learner pass")
    client = client_for(blog_app, learner)

    assert client.get("/api/blog/posts").status_code == 403
    assert (
        client.post("/api/blog/posts", json={"title": "Nope", "content": "x"}).status_code
        == 403
    )
    response = client.get("/blog/manage", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/blog"


def test_drafts_are_hidden_and_slugs_are_unique(admin_client):
    draft = admin_client.post(
        "/api/blog/posts",
        json={"title": "Bản nháp", "content": "Nội dung nháp", "status": "draft"},
    ).json()["post"]
    assert admin_client.get(f"/blog/{draft['slug']}").status_code == 404
    assert "Bản nháp" not in admin_client.get("/blog").text

    published = admin_client.post(
        "/api/blog/posts",
        json={"title": "Bản nháp", "content": "Nội dung thật", "status": "published"},
    ).json()["post"]
    assert published["slug"] == "ban-nhap-2"
    assert admin_client.get(f"/blog/{published['slug']}").status_code == 200

    update = admin_client.put(
        f"/api/blog/posts/{draft['id']}", json={"status": "published"}
    )
    assert update.status_code == 200
    assert admin_client.get(f"/blog/{draft['slug']}").status_code == 200


def test_editors_manage_all_posts_and_validation_errors(editor_client, blog_app):
    post = editor_client.post(
        "/api/blog/posts",
        json={"title": "Bài chung", "content": "Nội dung", "status": "published"},
    ).json()["post"]

    other_editor = auth.create_editor_account(
        "writer2", "Second Writer", "another secure editor pass"
    )
    other = client_for(blog_app, other_editor)
    updated = other.put(
        f"/api/blog/posts/{post['id']}",
        json={"title": "Bài chung đã sửa", "content": "Nội dung mới"},
    )
    assert updated.status_code == 200
    assert updated.json()["post"]["title"] == "Bài chung đã sửa"
    assert len(other.get("/api/blog/posts").json()["posts"]) == 1

    assert (
        editor_client.post(
            "/api/blog/posts",
            json={"title": "Sai trạng thái", "content": "x", "status": "weird"},
        ).status_code
        == 400
    )
    assert (
        editor_client.post(
            "/api/blog/posts",
            json={"title": "Rỗng", "content": "", "status": "published"},
        ).status_code
        == 400
    )
    assert (
        editor_client.post(
            "/api/blog/posts",
            json={"title": "Trùng slug", "content": "x", "slug": post["slug"]},
        ).status_code
        == 400
    )

    assert other.delete(f"/api/blog/posts/{post['id']}").status_code == 200
    assert other.get(f"/api/blog/posts/{post['id']}").status_code == 404


def test_blog_markdown_escapes_raw_html(admin_client):
    post = admin_client.post(
        "/api/blog/posts",
        json={
            "title": "An toàn",
            "content": "<script>alert(1)</script>\n\nNội dung",
            "status": "published",
        },
    ).json()["post"]

    detail = admin_client.get(f"/blog/{post['slug']}")
    assert detail.status_code == 200
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in detail.text
    assert "<script>alert(1)</script>" not in detail.text
