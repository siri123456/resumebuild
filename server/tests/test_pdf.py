import asyncio
import io
import time

import pytest
from pypdf import PdfReader

from resumebuild import files, storage
from resumebuild.models import Contact, Resume, Role
from resumebuild.pdf import PdfResult, application_ready, pdf_filename, render_pdf


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    return tmp_path


def _resume(name: str = "Asha Rao", roles: int = 1) -> Resume:
    return Resume(
        contact=Contact(name=name, email="asha@example.com", phone="+91 98765 43210"),
        summary="QA lead with 8 years building test automation.",
        experience=[Role(title=f"Lead SDET {i}", company="Acme", start="Jan 2022",
                         bullets=["Cut regression time by 70% with Playwright and GitHub Actions"] * 5)
                    for i in range(roles)],
        skills=["Playwright", "Python"],
    )


def test_pdf_has_selectable_text_and_no_images():
    result = render_pdf(_resume(), "modern")
    assert result.data.startswith(b"%PDF")
    assert result.pages == 1
    reader = PdfReader(io.BytesIO(result.data))
    text = reader.pages[0].extract_text()
    assert "Asha Rao" in text and "Cut regression time by 70%" in text  # ATS can read it
    assert not reader.pages[0].images


def test_pdf_filename():
    assert pdf_filename(_resume("Asha Rao")) == "Asha_Rao_Resume.pdf"
    assert pdf_filename(_resume("José  O'Neil-Smith")) == "Jose_O_Neil_Smith_Resume.pdf"


def test_application_ready_passes_for_normal_resume():
    report = application_ready(render_pdf(_resume()))
    assert report["ready"] is True
    assert {c["check"] for c in report["checks"]} == {"file_name", "page_count", "no_images", "no_tables"}


def test_application_ready_flags_problems():
    long = render_pdf(_resume(roles=12))
    assert long.pages > 2
    bad = PdfResult(long.data, long.pages, "resume.pdf", long.html + "<img src=x><table></table>")
    report = application_ready(bad)
    assert report["ready"] is False
    failed = {c["check"] for c in report["checks"] if not c["passed"]}
    assert failed == {"file_name", "page_count", "no_images", "no_tables"}


def test_signed_links_verify_and_expire():
    stored = files.put("u1", b"%PDF-1.7 test", "Asha_Rao_Resume.pdf")
    assert files.get("u1", stored.file_id).path.read_bytes() == b"%PDF-1.7 test"
    assert files.get("u2", stored.file_id) is None  # other users can't see it

    url, exp = files.signed_url("u1", stored.file_id, ttl=60)
    token = url.rsplit("/", 1)[1]
    assert files.verify_token(token) == ("u1", stored.file_id)
    assert files.verify_token(token, now=exp + 1) is None  # expired
    assert files.verify_token(token.replace("u1.", "u2.", 1)) is None  # tampered user
    user, fid, _, sig = token.split(".")
    assert files.verify_token(f"{user}.{fid}.{int(time.time()) + 10**6}.{sig}") is None  # extended expiry
    assert files.verify_token("garbage") is None


def test_files_reject_unsafe_names():
    with pytest.raises(ValueError):
        files.put("../etc", b"x", "a.pdf")
    with pytest.raises(ValueError):
        files.put("u1", b"x", "../a.pdf")
    assert files.get("u1", "../../x") is None


def test_export_pdf_tool(monkeypatch):
    from resumebuild.server import export_pdf, mcp

    monkeypatch.setenv("RESUMEBUILD_USER", "u1")
    saved = storage.save_resume("u1", _resume())
    out = export_pdf(saved["id"], "compact")
    assert out["filename"] == "Asha_Rao_Resume.pdf" and out["pages"] == 1
    assert out["application_ready"]["ready"] is True
    assert files.verify_token(out["url"].rsplit("/", 1)[1])

    tools = {t.name: t for t in asyncio.run(mcp.list_tools())}
    assert tools["export_pdf"].annotations.read_only_hint is True
    with pytest.raises(ValueError):
        export_pdf("missing")
    with pytest.raises(ValueError):
        export_pdf(saved["id"], "fancy")
