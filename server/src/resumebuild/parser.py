"""Light-weight plain-text resume parsing.

Splits a pasted resume into sections and pulls out contact details and
bullet points. Deliberately dependency-free so it runs anywhere.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

SECTION_ALIASES: dict[str, tuple[str, ...]] = {
    "summary": ("summary", "profile", "objective", "about me", "professional summary"),
    "experience": ("experience", "work experience", "professional experience", "employment", "work history"),
    "education": ("education", "academics", "qualifications"),
    "skills": ("skills", "technical skills", "core skills", "key skills", "competencies"),
    "projects": ("projects", "key projects", "personal projects"),
    "certifications": ("certifications", "certificates", "licenses"),
}

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{8,}\d)")
LINKEDIN_RE = re.compile(r"linkedin\.com/[\w/-]+", re.I)
BULLET_RE = re.compile(r"^\s*(?:[-*•▪◦●]|\d+[.)])\s+(.*)")
DATE_RE = re.compile(
    r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{4}\b"
    r"|\b(?:19|20)\d{2}\s*[-–]\s*(?:(?:19|20)\d{2}|present|current)\b"
    r"|\b\d{1,2}/\d{4}\b",
    re.I,
)


@dataclass
class ParsedResume:
    text: str
    sections: dict[str, str] = field(default_factory=dict)
    bullets: list[str] = field(default_factory=list)
    email: str | None = None
    phone: str | None = None
    linkedin: str | None = None
    has_dates: bool = False

    @property
    def word_count(self) -> int:
        return len(re.findall(r"\b\w+\b", self.text))


def _match_heading(line: str) -> str | None:
    cleaned = re.sub(r"[^a-z ]", "", line.lower()).strip()
    if not cleaned or len(cleaned) > 40:
        return None
    for key, aliases in SECTION_ALIASES.items():
        if cleaned in aliases:
            return key
    return None


def parse_resume(text: str) -> ParsedResume:
    parsed = ParsedResume(text=text)
    current = "header"
    buckets: dict[str, list[str]] = {current: []}

    for raw in text.splitlines():
        line = raw.rstrip()
        heading = _match_heading(line)
        if heading:
            current = heading
            buckets.setdefault(current, [])
            continue
        buckets.setdefault(current, []).append(line)
        bullet = BULLET_RE.match(line)
        if bullet and current in ("experience", "projects", "header"):
            parsed.bullets.append(bullet.group(1).strip())

    parsed.sections = {k: "\n".join(v).strip() for k, v in buckets.items() if "\n".join(v).strip()}

    if m := EMAIL_RE.search(text):
        parsed.email = m.group(0)
    if m := PHONE_RE.search(text):
        parsed.phone = m.group(1).strip()
    if m := LINKEDIN_RE.search(text):
        parsed.linkedin = m.group(0)
    parsed.has_dates = bool(DATE_RE.search(text))
    return parsed
