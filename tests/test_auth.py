import re
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from thirtytutors import auth, live_session, memory, routes_api, routes_auth, routes_pages

pytestmark = pytest.mark.integration


def test_password_length_validation_accepts_eight_and_rejects_shorter_values():
    auth.validate_password("eight888")
    with pytest.raises(ValueError, match="8-128 characters"):
        auth.validate_password("seven77")


@pytest.fixture
def auth_client(isolated_data_dir):
    app = FastAPI()
    app.middleware("http")(auth.auth_middleware)
    app.include_router(routes_pages.router)
    app.include_router(routes_api.router)
    app.include_router(routes_auth.router)
    admin = auth.bootstrap_admin("admin", "Site Admin", "a secure admin pass")
    client = TestClient(app)
    client.cookies.set(auth.SESSION_COOKIE, auth.create_session(admin.id))
    return client, admin


def test_bootstrap_adopts_legacy_profiles_without_changing_learning_data(make_profile, make_conversation):
    profile = make_profile(name="Existing learner")
    conversation = make_conversation(profile["id"])
    memory.insert_turn(conversation["id"], "user", "preserved transcript")

    admin = auth.bootstrap_admin("firstadmin", "First Admin", "a secure admin pass")

    assert admin.role == "admin"
    assert auth.account_owns_profile(admin.id, profile["id"])
    assert memory.get_turns(conversation["id"])[0]["text"] == "preserved transcript"
    with pytest.raises(ValueError, match="bootstrap is no longer available"):
        auth.bootstrap_admin("secondadmin", "Second Admin", "another secure password")


def test_learner_only_sees_owned_profiles_and_cannot_assign_admin_role(auth_client):
    client, admin = auth_client
    admin_profile = client.post("/api/profiles", json={"name": "Admin profile"}).json()
    rejected = client.post(
        "/api/admin/accounts",
        json={
            "username": "escalate",
            "display_name": "Escalate",
            "password": "a secure learner password",
            "role": "admin",
        },
    )
    assert rejected.status_code == 400

    created = client.post(
        "/api/admin/accounts",
        json={
            "username": "learner1",
            "display_name": "Learner One",
            "password": "a secure learner password",
        },
    )
    assert created.status_code == 200
    learner = created.json()["account"]
    learner_profile = created.json()["profile"]
    assert learner["role"] == "learner"
    assert auth.account_owns_profile(learner["id"], learner_profile["id"])

    client.post(
        "/api/auth/login",
        json={"username": "learner1", "password": "a secure learner password"},
    )
    listed_profiles = client.get("/api/profiles").json()["profiles"]
    assert listed_profiles == [learner_profile]
    assert client.get(f"/api/profiles/{admin_profile['id']}").status_code == 404
    assert client.get("/api/admin/accounts").status_code == 403
    assert client.get("/admin/accounts", follow_redirects=False).status_code == 303
    assert admin.role == "admin"


def test_login_cookie_is_http_only_and_password_reset_revokes_existing_sessions(auth_client):
    client, _ = auth_client
    learner_response = client.post(
        "/api/admin/accounts",
        json={
            "username": "learner2",
            "display_name": "Learner Two",
            "password": "another secure password",
        },
    )
    learner = learner_response.json()["account"]
    learner_client = TestClient(client.app)
    login_response = learner_client.post(
        "/api/auth/login",
        json={"username": "learner2", "password": "another secure password"},
    )
    assert login_response.status_code == 200
    cookie = login_response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=strict" in cookie
    assert learner_client.get("/api/auth/me").status_code == 200

    reset_response = client.put(
        f"/api/admin/accounts/{learner['id']}/password",
        json={"password": "a replacement secure password"},
    )
    assert reset_response.status_code == 200
    assert learner_client.get("/api/auth/me").status_code == 401
    assert learner_client.post(
        "/api/auth/login",
        json={"username": "learner2", "password": "another secure password"},
    ).status_code == 401
    assert learner_client.post(
        "/api/auth/login",
        json={"username": "learner2", "password": "a replacement secure password"},
    ).status_code == 200
    change_response = learner_client.post(
        "/api/auth/change-password",
        json={
            "current_password": "a replacement secure password",
            "new_password": "a third secure password",
        },
    )
    assert change_response.status_code == 200
    assert learner_client.get("/api/auth/me").status_code == 200


def test_authentication_is_required_for_pages_and_api(auth_client):
    client, _ = auth_client
    anonymous = TestClient(client.app)
    assert anonymous.get("/api/profiles").status_code == 401
    assert anonymous.get("/learn", follow_redirects=False).status_code == 303
    assert anonymous.get("/api/auth/status").status_code == 200


def test_root_is_public_and_learning_route_requires_login(auth_client):
    client, admin = auth_client
    anonymous = TestClient(client.app)

    root = anonymous.get("/", follow_redirects=False)
    assert root.status_code == 200
    assert "marketing-page" in root.text
    assert 'id="heroCtaBtn"' in root.text

    learning = anonymous.get("/learn", follow_redirects=False)
    assert learning.status_code == 303
    assert learning.headers["location"] == "/login?next=%2Flearn"

    client.cookies.set(auth.SESSION_COOKIE, auth.create_session(admin.id))
    assert client.get("/learn").status_code == 200


def test_landing_learning_cta_uses_login_then_returns_to_learn():
    landing_script = Path(__file__).parents[1] / "thirtytutors" / "static" / "UI" / "scripts" / "landing.js"
    script = landing_script.read_text(encoding="utf-8")
    assert "window.location.assign('/login?next=%2Flearn')" in script
    assert "selected ? '/learn'" in script


def test_public_browsing_keeps_learning_entry_points_behind_login(auth_client):
    client, admin = auth_client
    anonymous = TestClient(client.app)

    for path in ("/landing", "/support", "/whats-new"):
        response = anonymous.get(path)
        assert response.status_code == 200, path
    assert anonymous.get("/", follow_redirects=False).status_code == 200
    assert 'id="heroCtaBtn"' in anonymous.get("/landing").text

    support_response = anonymous.get("/api/support")
    assert support_response.status_code == 200
    assert support_response.json()["can_edit"] is False

    target = "/learn?profile_id=profile-1&conversation_id=conversation-1"
    response = anonymous.get(target, follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == (
        "/login?next=%2Flearn%3Fprofile_id%3Dprofile-1%26conversation_id%3Dconversation-1"
    )

    client.cookies.set(auth.SESSION_COOKIE, auth.create_session(admin.id))
    login_response = client.get("/login?next=%2Flearn%3Fprofile_id%3Dprofile-1", follow_redirects=False)
    assert login_response.status_code == 303
    assert login_response.headers["location"] == "/learn?profile_id=profile-1"


@pytest.mark.parametrize(
    "destination",
    [
        "https://evil.example/",
        "//evil.example/",
        "/",
        "/support",
        "/login",
        "/admin/accounts#fragment",
        "/%2f%2fevil.example/",
    ],
)
def test_login_destination_rejects_unsafe_or_non_learning_routes(destination):
    assert auth.safe_login_destination(destination) is None


def test_login_destination_preserves_safe_learning_route_query():
    assert auth.safe_login_destination("/learn?profile_id=p1&conversation_id=c1") == (
        "/learn?profile_id=p1&conversation_id=c1"
    )


def test_all_non_public_api_routes_require_authentication(auth_client):
    client, _ = auth_client
    anonymous = TestClient(client.app)
    public_routes = {
        ("/api/auth/status", "GET"),
        ("/api/auth/login", "POST"),
        ("/api/support", "GET"),
    }

    for route in client.app.routes:
        path = getattr(route, "path", "")
        if not path.startswith("/api/"):
            continue
        path = re.sub(r"\{[^}]+\}", "scope-probe", path)
        for method in getattr(route, "methods", set()):
            if (route.path, method) in public_routes:
                continue
            response = anonymous.request(method, path)
            assert response.status_code == 401, f"{method} {route.path} was not protected"


def test_all_learning_pages_require_authentication(auth_client):
    client, _ = auth_client
    anonymous = TestClient(client.app)
    public_pages = {"/", "/login", "/landing", "/support", "/whats-new"}

    for route in routes_pages.router.routes:
        if route.path in public_pages:
            assert anonymous.get(route.path, follow_redirects=False).status_code == 200
            continue
        response = anonymous.get(route.path, follow_redirects=False)
        assert response.status_code == 303, f"GET {route.path} was not redirected"


def test_all_profile_routes_are_scoped_to_account_ownership(auth_client):
    admin_client, _ = auth_client
    profile = admin_client.post("/api/profiles", json={"name": "Private"}).json()
    learner = auth.create_learner_account("scopetest", "Scope Test", "a secure learner password")
    learner_client = TestClient(admin_client.app)
    learner_client.cookies.set(auth.SESSION_COOKIE, auth.create_session(learner.id))

    for route in admin_client.app.routes:
        path = getattr(route, "path", "")
        if "/api/profiles/{profile_id}" not in path:
            continue
        scoped_path = re.sub(r"\{[^}]+\}", profile["id"], path)
        for method in getattr(route, "methods", set()):
            response = learner_client.request(method, scoped_path)
            assert response.status_code == 404, f"{method} {path} was not scoped"

    assert learner_client.post("/api/profiles/import").status_code == 403


def test_websocket_rejects_cross_origin_and_non_owner_before_live_session(make_profile, isolated_data_dir):
    profile = make_profile(name="Private profile")
    admin = auth.bootstrap_admin("admin", "Site Admin", "a secure admin pass")
    auth.link_profile(admin.id, profile["id"])
    learner = auth.create_learner_account("student1", "Student", "a secure learner password")
    app = FastAPI()
    app.include_router(live_session.router)

    client = TestClient(app)
    client.cookies.set(auth.SESSION_COOKIE, auth.create_session(learner.id))
    with client.websocket_connect("/ws/session", headers={"origin": "http://testserver"}) as websocket:
        websocket.send_json({"type": "init", "profile_id": profile["id"]})
        assert websocket.receive_json()["type"] == "error"

    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/session", headers={"origin": "http://evil.example"}):
            pass
