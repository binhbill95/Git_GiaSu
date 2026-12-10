"""Blog authoring API for administrators and blog editors."""

from fastapi import APIRouter, HTTPException, Request

from . import auth, blog

router = APIRouter()


def _require_editor(request: Request) -> auth.AuthenticatedAccount:
    account = getattr(request.state, "auth_account", None)
    if account is None or account.role not in {"admin", "editor"}:
        raise HTTPException(403, "Blog editor access required.")
    return account


async def _json_object(request: Request) -> dict:
    try:
        payload = await request.json()
    except ValueError as exc:
        raise HTTPException(400, "Invalid JSON body.") from exc
    if not isinstance(payload, dict):
        raise HTTPException(400, "Invalid JSON body.")
    return payload


@router.get("/api/blog/posts")
def list_posts(request: Request):
    _require_editor(request)
    return {"posts": blog.list_posts()}


@router.get("/api/blog/posts/{post_id}")
def get_post(post_id: str, request: Request):
    _require_editor(request)
    post = blog.get_post(post_id)
    if post is None:
        raise HTTPException(404, "Post not found.")
    return {"post": post}


@router.post("/api/blog/posts")
async def create_post(request: Request):
    account = _require_editor(request)
    payload = await _json_object(request)
    try:
        post = blog.create_post(
            account.id,
            title=payload.get("title"),
            summary=payload.get("summary") or "",
            content=payload.get("content") or "",
            slug=payload.get("slug") or "",
            status=payload.get("status") or "draft",
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"post": post}


@router.put("/api/blog/posts/{post_id}")
async def update_post(post_id: str, request: Request):
    _require_editor(request)
    payload = await _json_object(request)
    try:
        post = blog.update_post(post_id, payload)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if post is None:
        raise HTTPException(404, "Post not found.")
    return {"post": post}


@router.delete("/api/blog/posts/{post_id}")
def delete_post(post_id: str, request: Request):
    _require_editor(request)
    if not blog.delete_post(post_id):
        raise HTTPException(404, "Post not found.")
    return {"deleted": True}
