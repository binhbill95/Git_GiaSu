"""Login, session, password, and administrator account-management routes."""

import csv
import io
import logging
from datetime import UTC, datetime

from fastapi import APIRouter, File, HTTPException, Request, Response, UploadFile

from . import auth, profiles_store
from .profiles_store import load_profiles

router = APIRouter()
logger = logging.getLogger(__name__)

MAX_IMPORT_BYTES = 1_000_000
MAX_IMPORT_ROWS = 200
MAX_NAME_LENGTH = 100
IMPORT_REQUIRED_COLUMNS = ("username", "display_name", "password")
IMPORT_COLUMN_ALIASES = {
    "name": "display_name",
    "full_name": "display_name",
    "student_name": "display_name",
    "profile": "profile_name",
    "profile_names": "profile_name",
}


def _client_host(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _require_admin(request: Request) -> auth.AuthenticatedAccount:
    account = getattr(request.state, "auth_account", None)
    if account is None or account.role != "admin":
        raise HTTPException(403, "Administrator access required.")
    return account


def _create_account(
    username: str,
    display_name: str,
    password: str,
    role: str = "learner",
    profile_name: str | None = None,
) -> tuple[auth.AuthenticatedAccount, dict]:
    display_name = display_name.strip()
    if not display_name:
        raise ValueError("Display name is required.")
    if len(display_name) > MAX_NAME_LENGTH:
        raise ValueError(f"Display name must be {MAX_NAME_LENGTH} characters or fewer.")
    profile_name = (profile_name or display_name).strip() or display_name
    if len(profile_name) > MAX_NAME_LENGTH:
        raise ValueError(f"Profile name must be {MAX_NAME_LENGTH} characters or fewer.")

    account = auth.create_account(username, display_name, password, role)
    try:
        profile = profiles_store.new_profile(profile_name)
        profiles_store.upsert_profile(profile)
        auth.link_profile(account.id, profile["id"])
    except Exception:
        auth.delete_account(account.id)
        if "profile" in locals():
            profiles_store.delete_profile(profile["id"])
        raise
    return account, profile


def _csv_response(content: str, filename: str) -> Response:
    return Response(
        content="\ufeff" + content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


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
def list_accounts(request: Request):
    _require_admin(request)
    return {"accounts": auth.list_accounts()}


@router.get("/api/admin/accounts/export")
def export_learners(request: Request):
    _require_admin(request)
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(["username", "display_name", "profile_name", "created_at"])
    for account in auth.list_accounts():
        if account["role"] != "learner":
            continue
        profile_names = "; ".join(profile["name"] for profile in account["profiles"])
        writer.writerow(
            [
                account["username"],
                account["display_name"],
                profile_names,
                account["created_at"],
            ]
        )
    filename = f"tutorflow-learners-{datetime.now(UTC):%Y%m%d}.csv"
    return _csv_response(buffer.getvalue(), filename)


@router.get("/api/admin/accounts/import-template")
def import_template(request: Request):
    _require_admin(request)
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(["username", "display_name", "password", "profile_name"])
    writer.writerow(["hocvien01", "Nguyen Van A", "MatKhau@123", "Nguyen Van A"])
    return _csv_response(buffer.getvalue(), "tutorflow-learners-template.csv")


@router.post("/api/admin/accounts")
async def create_learner(request: Request):
    _require_admin(request)
    try:
        payload = await request.json()
    except ValueError as exc:
        raise HTTPException(400, "Invalid JSON body.") from exc
    if not isinstance(payload, dict):
        raise HTTPException(400, "Invalid JSON body.")
    role = payload.get("role", "learner")
    if role not in {"learner", "editor"}:
        raise HTTPException(400, "Role must be learner or editor.")
    username = payload.get("username")
    display_name = payload.get("display_name")
    password = payload.get("password")
    if not all(isinstance(value, str) for value in (username, display_name, password)):
        raise HTTPException(400, "Username, display name, and password are required.")
    try:
        account, profile = _create_account(username, display_name, password, role)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {
        "account": auth.public_account(account),
        "profile": {"id": profile["id"], "name": profile["name"]},
    }


@router.post("/api/admin/accounts/import")
async def import_learners(request: Request, file: UploadFile = File(...)):
    _require_admin(request)
    raw = await file.read(MAX_IMPORT_BYTES + 1)
    if len(raw) > MAX_IMPORT_BYTES:
        raise HTTPException(413, "CSV file is too large. The limit is 1 MB.")
    if not raw.strip():
        raise HTTPException(400, "CSV file is empty.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(400, "CSV file must be UTF-8 encoded.") from exc

    try:
        rows = list(csv.reader(io.StringIO(text)))
    except csv.Error as exc:
        raise HTTPException(400, "CSV file could not be parsed.") from exc
    if not rows:
        raise HTTPException(400, "CSV file is empty.")

    header = [cell.strip().lower() for cell in rows[0]]
    header = [IMPORT_COLUMN_ALIASES.get(column, column) for column in header]
    if not all(header) or len(set(header)) != len(header):
        raise HTTPException(400, "CSV column names must be unique and non-empty.")
    missing = [column for column in IMPORT_REQUIRED_COLUMNS if column not in header]
    if missing:
        raise HTTPException(400, f"Missing required columns: {', '.join(missing)}.")

    data_rows = []
    for row in rows[1:]:
        if any(cell.strip() for cell in row):
            data_rows.append(row)
    if not data_rows:
        raise HTTPException(400, "CSV file does not contain any data rows.")
    if len(data_rows) > MAX_IMPORT_ROWS:
        raise HTTPException(400, f"A single import can contain at most {MAX_IMPORT_ROWS} rows.")

    results = []
    created = 0
    for row_number, row in enumerate(data_rows, start=2):
        padded = row + [""] * (len(header) - len(row))
        values = dict(zip(header, padded))
        username = values.get("username", "").strip()
        display_name = values.get("display_name", "")
        password = values.get("password", "")
        profile_name = values.get("profile_name", "").strip() or None
        if not username:
            results.append(
                {
                    "row": row_number,
                    "username": "",
                    "status": "failed",
                    "error": "Username is required.",
                }
            )
            continue
        try:
            account, profile = _create_account(
                username, display_name, password, "learner", profile_name
            )
        except ValueError as exc:
            results.append(
                {
                    "row": row_number,
                    "username": username,
                    "status": "failed",
                    "error": str(exc),
                }
            )
        except Exception:
            logger.exception("Bulk learner import failed on row %s", row_number)
            results.append(
                {
                    "row": row_number,
                    "username": username,
                    "status": "failed",
                    "error": "Could not create this learner.",
                }
            )
        else:
            created += 1
            results.append(
                {
                    "row": row_number,
                    "username": account.username,
                    "status": "created",
                    "account_id": account.id,
                    "profile_id": profile["id"],
                }
            )

    return {
        "total": len(data_rows),
        "created": created,
        "failed": len(data_rows) - created,
        "results": results,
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
