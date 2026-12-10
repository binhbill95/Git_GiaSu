import json
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from thirtytutors import routes_api, support

pytestmark = pytest.mark.integration


@pytest.fixture
def client():
    app = FastAPI()

    @app.middleware("http")
    async def fake_auth(request, call_next):
        role = request.headers.get("x-test-role")
        if role:
            request.state.auth_account = SimpleNamespace(role=role)
        return await call_next(request)

    app.include_router(routes_api.router)
    return TestClient(app)


def test_support_settings_default_and_persist(isolated_data_dir):
    assert support.load_support_info() == support.DEFAULT_SUPPORT_INFO

    updated = support.save_support_info(
        {
            "message": "We can help.",
            "zalo_url": "https://zalo.me/84901234567",
            "email": "help@example.com",
            "phone": "+84 90 123 4567",
            "hours": "Weekdays, 9-5",
        }
    )

    assert support.load_support_info() == updated
    assert json.loads((isolated_data_dir / "support.json").read_text(encoding="utf-8")) == updated


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("zalo_url", "javascript:alert(1)"),
        ("zalo_url", "https://user:pass@zalo.me/123"),
        ("email", "not-an-email"),
        ("phone", "call me maybe"),
        ("message", "x" * 1001),
    ],
)
def test_support_settings_reject_invalid_values(field, value):
    payload = support.DEFAULT_SUPPORT_INFO.copy()
    payload[field] = value
    with pytest.raises(ValueError):
        support.validate_support_info(payload)


def test_support_api_allows_only_admin_edits(client):
    response = client.get("/api/support")
    assert response.status_code == 200
    assert response.json() == {"support": support.DEFAULT_SUPPORT_INFO, "can_edit": False}

    payload = support.DEFAULT_SUPPORT_INFO | {"zalo_url": "https://zalo.me/84901234567"}
    response = client.put("/api/support", json=payload)
    assert response.status_code == 403

    response = client.put("/api/support", json=payload, headers={"x-test-role": "learner"})
    assert response.status_code == 403

    response = client.put("/api/support", json=payload, headers={"x-test-role": "admin"})
    assert response.status_code == 200
    assert response.json() == {"support": payload}
    data = client.get("/api/support", headers={"x-test-role": "admin"}).json()
    assert data["can_edit"] is True
    assert data["support"] == payload


def test_support_api_rejects_bad_contact_details(client):
    response = client.put(
        "/api/support",
        json=support.DEFAULT_SUPPORT_INFO | {"zalo_url": "javascript:alert(1)"},
        headers={"x-test-role": "admin"},
    )
    assert response.status_code == 400
