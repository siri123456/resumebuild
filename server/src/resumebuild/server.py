"""ResumeBuild MCP server.

Run locally:      python -m resumebuild.server            (streamable HTTP on :8000/mcp)
Run over stdio:   python -m resumebuild.server --stdio    (for local desktop testing)

Claude / ChatGPT do the writing; this server provides what a model can't do
alone: consistent scoring, keyword targeting, saved versions and templates.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from starlette.requests import Request
from starlette.responses import FileResponse, PlainTextResponse, Response

from . import files, storage
from .keywords import match_keywords
from .models import Resume
from .render import TEMPLATES, render_html
from .scoring import score_resume as _score

mcp = MCPServer(
    name="resumebuild",
    title="ResumeBuild",
    version="0.2.0",
    instructions=(
        "ResumeBuild scores resumes, finds missing job keywords, stores resume versions and "
        "renders ATS-friendly templates and PDFs. Typical flow: score_resume -> rewrite weak "
        "bullets yourself -> save_resume -> render_resume or export_pdf. Never invent "
        "experience, employers, dates or metrics the user has not given you; ask instead."
    ),
)

READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)
WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False)
DESTRUCTIVE = ToolAnnotations(read_only_hint=False, destructive_hint=True, idempotent_hint=True, open_world_hint=False)


def _current_user() -> str:
    # TODO(Phase 3): take the user id from the verified OAuth access token.
    return os.environ.get("RESUMEBUILD_USER", "local")


@mcp.tool(title="Score resume", annotations=READ_ONLY)
def score_resume(resume_text: str, job_description: str | None = None) -> dict:
    """Score a resume 0-100 with a breakdown (content, format, optimization, best practices)
    and a prioritised list of issues. Pass a job description to include keyword matching."""
    return _score(resume_text, job_description)


@mcp.tool(title="Match job keywords", annotations=READ_ONLY)
def match_job_keywords(resume_text: str, job_description: str) -> dict:
    """List the important keywords in a job description and which ones the resume
    already contains or is missing."""
    return match_keywords(resume_text, job_description)


@mcp.tool(title="Save resume", annotations=WRITE)
def save_resume(resume: Resume, resume_id: str | None = None, label: str | None = None) -> dict:
    """Save a structured resume. Pass resume_id to update an existing version,
    or omit it to create a new one (e.g. a version tailored to one job)."""
    return storage.save_resume(_current_user(), resume, resume_id, label)


@mcp.tool(title="List resumes", annotations=READ_ONLY)
def list_resumes() -> list[dict]:
    """List the user's saved resumes (id, label, last updated)."""
    return storage.list_resumes(_current_user())


@mcp.tool(title="Get resume", annotations=READ_ONLY)
def get_resume(resume_id: str) -> dict:
    """Fetch a saved resume, including its plain-text form for scoring."""
    r = storage.get_resume(_current_user(), resume_id)
    if r is None:
        raise ValueError(f"No resume with id {resume_id}")
    return {"resume": r.model_dump(), "text": r.to_text()}


@mcp.tool(title="Delete resume", annotations=DESTRUCTIVE)
def delete_resume(resume_id: str) -> dict:
    """Permanently delete a saved resume."""
    return {"deleted": storage.delete_resume(_current_user(), resume_id)}


@mcp.tool(title="List templates", annotations=READ_ONLY)
def list_templates() -> list[str]:
    """List the available resume templates."""
    return sorted(TEMPLATES)


@mcp.tool(title="Render resume", annotations=READ_ONLY)
def render_resume(resume_id: str, template: str = "simple") -> dict:
    """Render a saved resume as ATS-friendly HTML using a template."""
    r = storage.get_resume(_current_user(), resume_id)
    if r is None:
        raise ValueError(f"No resume with id {resume_id}")
    if template not in TEMPLATES:
        raise ValueError(f"Unknown template '{template}'. Options: {', '.join(sorted(TEMPLATES))}")
    return {"template": template, "html": render_html(r, template)}


@mcp.tool(title="Export PDF", annotations=READ_ONLY)
def export_pdf(resume_id: str, template: str = "simple") -> dict:
    """Export a saved resume as an ATS-friendly PDF. Returns a download link that expires
    (give it to the user as-is), the page count and an "application ready" check
    (file name, page count, no images or tables)."""
    from .pdf import application_ready, render_pdf

    user = _current_user()
    r = storage.get_resume(user, resume_id)
    if r is None:
        raise ValueError(f"No resume with id {resume_id}")
    if template not in TEMPLATES:
        raise ValueError(f"Unknown template '{template}'. Options: {', '.join(sorted(TEMPLATES))}")
    result = render_pdf(r, template)
    stored = files.put(user, result.data, result.filename)
    url, expires_at = files.signed_url(user, stored.file_id)
    return {
        "url": url,
        "expires_at": datetime.fromtimestamp(expires_at, timezone.utc).isoformat(timespec="seconds"),
        "filename": result.filename,
        "template": template,
        "pages": result.pages,
        "size_bytes": len(result.data),
        "application_ready": application_ready(result),
    }


@mcp.custom_route("/files/{token}", methods=["GET"], include_in_schema=False)
async def download_file(request: Request) -> Response:
    """Serve a generated file to whoever holds an unexpired signed link."""
    found = files.verify_token(request.path_params["token"])
    stored = files.get(*found) if found else None
    if stored is None:
        return PlainTextResponse("This link is invalid or has expired. Export the PDF again.",
                                 status_code=404)
    return FileResponse(stored.path, media_type="application/pdf", filename=stored.filename,
                        headers={"Cache-Control": "private, no-store"})


def main() -> None:
    if "--stdio" in sys.argv:
        mcp.run("stdio")
    else:
        mcp.run("streamable-http", host=os.environ.get("HOST", "127.0.0.1"),
                port=int(os.environ.get("PORT", "8000")))


if __name__ == "__main__":
    main()
