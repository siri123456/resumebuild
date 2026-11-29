"""Resume storage.

v0: one JSON file per user on local disk. Swap for Postgres/Supabase before
launch (see CHECKLIST.md, Phase 3). The interface stays the same.
"""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .models import Resume

DATA_DIR = Path(os.environ.get("RESUMEBUILD_DATA_DIR", ".data"))
_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def _user_file(user_id: str) -> Path:
    if not _SAFE_ID.match(user_id):
        raise ValueError("invalid user id")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR / f"{user_id}.json"


def _load(user_id: str) -> dict:
    f = _user_file(user_id)
    return json.loads(f.read_text()) if f.exists() else {}


def _save(user_id: str, data: dict) -> None:
    _user_file(user_id).write_text(json.dumps(data, indent=2))


def save_resume(user_id: str, resume: Resume, resume_id: str | None = None, label: str | None = None) -> dict:
    data = _load(user_id)
    rid = resume_id or uuid.uuid4().hex[:10]
    data[rid] = {
        "id": rid,
        "label": label or data.get(rid, {}).get("label") or resume.contact.name,
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "resume": resume.model_dump(),
    }
    _save(user_id, data)
    return {"id": rid, "label": data[rid]["label"], "updated_at": data[rid]["updated_at"]}


def get_resume(user_id: str, resume_id: str) -> Resume | None:
    item = _load(user_id).get(resume_id)
    return Resume.model_validate(item["resume"]) if item else None


def list_resumes(user_id: str) -> list[dict]:
    return [{k: v[k] for k in ("id", "label", "updated_at")} for v in _load(user_id).values()]


def delete_resume(user_id: str, resume_id: str) -> bool:
    data = _load(user_id)
    if resume_id not in data:
        return False
    del data[resume_id]
    _save(user_id, data)
    return True
