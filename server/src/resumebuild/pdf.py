"""PDF export (HTML template -> PDF via WeasyPrint) and the "application ready" check.

WeasyPrint needs Pango on the host (``apt-get install libpango-1.0-0
libpangoft2-1.0-0 libharfbuzz-subset0`` on Debian/Ubuntu). Template fonts fall
back to whatever is installed, so the production image should install them.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from .models import Resume
from .render import render_html

MAX_PAGES = 2


@dataclass(frozen=True)
class PdfResult:
    data: bytes
    pages: int
    filename: str
    html: str


def pdf_filename(resume: Resume) -> str:
    """Recruiter-friendly file name, e.g. ``Asha_Rao_Resume.pdf``."""
    name = unicodedata.normalize("NFKD", resume.contact.name).encode("ascii", "ignore").decode()
    words = re.findall(r"[A-Za-z0-9]+", name)[:4]
    return "_".join(words + ["Resume"]) + ".pdf"


def render_pdf(resume: Resume, template: str = "simple") -> PdfResult:
    from weasyprint import HTML  # imported lazily: it is slow to import and needs Pango

    html = render_html(resume, template)
    document = HTML(string=html).render()
    return PdfResult(document.write_pdf(), len(document.pages), pdf_filename(resume), html)


def application_ready(result: PdfResult) -> dict:
    """Checks a recruiter or ATS cares about before the file is sent."""
    checks: list[dict] = []

    def check(name: str, passed: bool, message: str) -> None:
        checks.append({"check": name, "passed": passed, "message": message})

    named = bool(re.fullmatch(r"[A-Za-z0-9]+(_[A-Za-z0-9]+)*_Resume\.pdf", result.filename))
    check("file_name", named,
          f"File name '{result.filename}' " + ("identifies you." if named else
          "should be FirstName_LastName_Resume.pdf."))
    check("page_count", result.pages <= MAX_PAGES,
          f"{result.pages} page(s). " + ("Good." if result.pages <= MAX_PAGES else
          f"Trim to {MAX_PAGES} pages or fewer; recruiters rarely read further."))
    lower = result.html.lower()
    no_images = not re.search(r"<(img|svg|picture|canvas)\b", lower)
    check("no_images", no_images,
          "No images." if no_images else "Remove images and icons: ATS parsers skip them.")
    no_tables = "<table" not in lower
    check("no_tables", no_tables,
          "No tables." if no_tables else "Avoid tables for content: ATS parsers often scramble them.")
    return {"ready": all(c["passed"] for c in checks), "checks": checks}
