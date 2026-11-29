"""Generated-file storage (PDF exports) with expiring download links.

v0: files on local disk under ``RESUMEBUILD_DATA_DIR/files/<user>/``, served by
the MCP server's own ``/files/<token>`` route. A link is an HMAC-signed token
carrying the user id, file id and expiry, so it works without a login and
stops working after ``RESUMEBUILD_LINK_TTL`` seconds.

Swap for S3 / Cloudflare R2 / Supabase Storage before launch (CHECKLIST.md,
Phase 2): keep ``put`` / ``signed_url`` and let the bucket's presigned URLs
replace ``verify_token`` + the route. Old files are not cleaned up yet; a
bucket lifecycle rule should handle that in production.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
import secrets
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from . import storage

_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_SAFE_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,120}$")

# Without a configured secret, links only last for this process's lifetime.
# Set RESUMEBUILD_SECRET in any deployed environment.
_SECRET = os.environ.get("RESUMEBUILD_SECRET", "").encode() or secrets.token_bytes(32)


def link_ttl() -> int:
    return int(os.environ.get("RESUMEBUILD_LINK_TTL", "3600"))


def public_base_url() -> str:
    default = f"http://{os.environ.get('HOST', '127.0.0.1')}:{os.environ.get('PORT', '8000')}"
    return os.environ.get("RESUMEBUILD_PUBLIC_URL", default).rstrip("/")


def _files_dir(user_id: str) -> Path:
    if not _SAFE_ID.match(user_id):
        raise ValueError("invalid user id")
    return storage.DATA_DIR / "files" / user_id


@dataclass(frozen=True)
class StoredFile:
    file_id: str
    filename: str
    path: Path


def put(user_id: str, data: bytes, filename: str) -> StoredFile:
    """Store bytes for a user under a new id. ``filename`` is the download name."""
    if not _SAFE_NAME.match(filename):
        raise ValueError("invalid file name")
    file_id = uuid.uuid4().hex
    folder = _files_dir(user_id) / file_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    path.write_bytes(data)
    return StoredFile(file_id, filename, path)


def get(user_id: str, file_id: str) -> StoredFile | None:
    if not _SAFE_ID.match(file_id):
        return None
    folder = _files_dir(user_id) / file_id
    if not folder.is_dir():
        return None
    entries = [p for p in folder.iterdir() if p.is_file()]
    return StoredFile(file_id, entries[0].name, entries[0]) if entries else None


def _sign(payload: str) -> str:
    mac = hmac.new(_SECRET, payload.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac[:18]).decode().rstrip("=")


def make_token(user_id: str, file_id: str, expires_at: int) -> str:
    payload = f"{user_id}.{file_id}.{expires_at}"
    return f"{payload}.{_sign(payload)}"


def verify_token(token: str, now: float | None = None) -> tuple[str, str] | None:
    """Return (user_id, file_id) for a valid, unexpired token, else None."""
    parts = token.split(".")
    if len(parts) != 4:
        return None
    user_id, file_id, exp, sig = parts
    if not exp.isdigit() or not hmac.compare_digest(sig, _sign(f"{user_id}.{file_id}.{exp}")):
        return None
    if int(exp) < (time.time() if now is None else now):
        return None
    return user_id, file_id


def signed_url(user_id: str, file_id: str, ttl: int | None = None) -> tuple[str, int]:
    """A download URL for a stored file and its expiry (unix seconds)."""
    expires_at = int(time.time()) + (link_ttl() if ttl is None else ttl)
    return f"{public_base_url()}/files/{make_token(user_id, file_id, expires_at)}", expires_at
