"""Server-wide support contact settings for the local TutorFlow instance."""

import ipaddress
import json
import os
import re
from urllib.parse import urlsplit

from .constants import DATA_DIR

SUPPORT_FILE = DATA_DIR / "support.json"

DEFAULT_SUPPORT_INFO = {
    "message": "",
    "zalo_url": "",
    "email": "",
    "phone": "",
    "hours": "",
}

_FIELD_LIMITS = {
    "message": 1000,
    "zalo_url": 2048,
    "email": 254,
    "phone": 40,
    "hours": 200,
}


def load_support_info() -> dict[str, str]:
    if not SUPPORT_FILE.exists():
        return DEFAULT_SUPPORT_INFO.copy()
    try:
        saved = json.loads(SUPPORT_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError("The support settings file contains invalid JSON.") from exc
    if not isinstance(saved, dict):
        raise RuntimeError("The support settings file must contain a JSON object.")
    return validate_support_info(saved)


def save_support_info(payload: object) -> dict[str, str]:
    normalized = validate_support_info(payload)
    SUPPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = SUPPORT_FILE.with_name(f".{SUPPORT_FILE.name}.tmp")
    try:
        temporary_path.write_text(json.dumps(normalized, indent=2), encoding="utf-8")
        os.replace(temporary_path, SUPPORT_FILE)
    finally:
        temporary_path.unlink(missing_ok=True)
    return normalized


def validate_support_info(payload: object) -> dict[str, str]:
    if not isinstance(payload, dict):
        raise ValueError("Support settings must be a JSON object.")
    unknown_fields = set(payload) - set(DEFAULT_SUPPORT_INFO)
    if unknown_fields:
        raise ValueError(f"Unknown support setting: {', '.join(sorted(unknown_fields))}.")

    normalized = {}
    for field, max_length in _FIELD_LIMITS.items():
        value = payload.get(field, "")
        if not isinstance(value, str):
            raise ValueError(f"{field} must be text.")
        value = value.strip()
        if len(value) > max_length:
            raise ValueError(f"{field} must be {max_length} characters or fewer.")
        normalized[field] = value

    zalo_url = normalized["zalo_url"]
    if zalo_url:
        parsed_url = urlsplit(zalo_url)
        if (
            parsed_url.scheme not in {"http", "https"}
            or not parsed_url.hostname
            or parsed_url.username is not None
            or parsed_url.password is not None
        ):
            raise ValueError("Zalo link must be a valid HTTP or HTTPS URL.")

    email = normalized["email"]
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid support email address.")

    phone = normalized["phone"]
    if phone and (
        not re.fullmatch(r"[+0-9().\-\s]+", phone)
        or sum(character.isdigit() for character in phone) < 6
    ):
        raise ValueError("Enter a valid support phone number.")

    return normalized


def is_local_admin_request(request) -> bool:
    """Treat the local machine operator as the administrator in desktop mode."""
    client = request.client
    if client is None:
        return False
    try:
        return ipaddress.ip_address(client.host).is_loopback
    except ValueError:
        return False
