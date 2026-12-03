"""Login, session, password, and administrator account-management routes."""

from fastapi import APIRouter, HTTPException, Request, Response

from . import auth, profiles_store
from .profiles_store import load_profiles

router = APIRouter()


def _client_host(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _set_session_cookie(response: Response, request: Request, token: str) -> None:
    response.set_cookie(
        auth.SESSION_COOKIE,
        token,
        max_age=auth.SESSION_SECONDS,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="strict",
        path="/",
    )


@router.get("/api/auth/status")
def auth_status():
    return {"bootstrap_required": auth.account_count() == 0}


@router.post("/api/auth/login")
async def login(request: Request):
    if not auth.same_origin(request):
        raise HTTPException(403, "Cross-origin request rejected.")
    try:
        payload = await request.json()
    except ValueError as exc:
        raise HTTPException(400, "Invalid JSON body.") from exc
    if not isinstance(payload, dict):
        raise HTTPException(400, "Invalid JSON body.")
    username = payload.get("username")
    password = payload.get("password")
    if (
        not isinstance(username, str)
        or len(username) > 64
        or not isinstance(password, str)
        or len(password) > auth.PASSWORD_MAX_LENGTH
    ):
        raise HTTPException(401, "Invalid username or password.")
    account = auth.authenticate(username, password, _client_host(request))
    if account is None:
        raise HTTPException(401, "Invalid username or password.")
    token = auth.create_session(account.id)
    response = Response(
        content='{"authenticated":true}',
        media_type="application/json",
    )
    _set_session_cookie(response, request, token)
    return response


@router.get("/api/auth/me")
def current_account(request: Request):
    account = request.state.auth_account
    profile_ids = set(auth.profile_ids_for_account(account))
    profiles = [
        {"id": profile["id"], "name": profile.get("name", "")}
        for profile in load_profiles()
        if profile.get("id") in profile_ids
    ]
    return {"account": auth.public_account(account), "profiles": profiles}


@router.post("/api/auth/logout")
def logout(request: Request):
    token = request.cookies.get(auth.SESSION_COOKIE)
    auth.revoke_session(token)
    response = Response(content='{"logged_out":true}', media_type="application/json")
    response.delete_cookie(
        auth.SESSION_COOKIE,
        path="/",
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="strict",
    )
    return response


@router.post("/api/auth/change-password")
async def update_password(request: Request):
    try:
        payload = await request.json()
        if not isinstance(payload, dict):
            raise ValueError("Both current and new passwords are required.")
        current_password = payload.get("current_password")
        new_password = payload.get("new_password")
        if not isinstance(current_password, str) or not isinstance(new_password, str):
            raise ValueError("Both current and new passwords are required.")
        changed = auth.change_password(request.state.auth_account.id, current_password, new_password)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not changed:
        raise HTTPException(401, "Current password is incorrect.")
    token = auth.create_session(request.state.auth_account.id)
    response = Response(content='{"changed":true}', media_type="application/json")
    _set_session_cookie(response, request, token)
    return response


@router.get("/api/admin/accounts")
def list_accounts():
    return {"accounts": auth.list_accounts()}


@router.post("/api/admin/accounts")
async def create_learner(request: Request):
    try:
        payload = await request.json()
    except ValueError as exc:
        raise HTTPException(400, "Invalid JSON body.") from exc
    if not isinstance(payload, dict):
        raise HTTPException(400, "Invalid JSON body.")
    if "role" in payload:
        raise HTTPException(400, "Account roles are assigned by the server.")
    username = payload.get("username")
    display_name = payload.get("display_name")
    password = payload.get("password")
    if not all(isinstance(value, str) for value in (username, display_name, password)):
        raise HTTPException(400, "Username, display name, and password are required.")
    try:
        account = auth.create_learner_account(username, display_name, password)
        profile = profiles_store.new_profile(display_name)
        profiles_store.upsert_profile(profile)
        auth.link_profile(account.id, profile["id"])
    except ValueError as exc:
        if "account" in locals():
            auth.delete_account(account.id)
        raise HTTPException(400, str(exc)) from exc
    except Exception:
        if "account" in locals():
            auth.delete_account(account.id)
        if "profile" in locals():
            profiles_store.delete_profile(profile["id"])
        raise
    return {
        "account": auth.public_account(account),
        "profile": {"id": profile["id"], "name": profile["name"]},
    }


@router.put("/api/admin/accounts/{account_id}/password")
async def reset_learner_password(account_id: str, request: Request):
    try:
        payload = await request.json()
        if not isinstance(payload, dict):
            raise ValueError("Password is required.")
        password = payload.get("password")
        if not isinstance(password, str):
            raise ValueError("Password is required.")
        auth.reset_learner_password(account_id, password)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"reset": True}
