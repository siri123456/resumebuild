"""Render a structured resume into ATS-friendly HTML.

Single-column layouts, real text (no images or tables for content), standard
section headings - the things applicant tracking systems parse reliably.
``pdf.py`` turns this same HTML into a PDF.
"""

from __future__ import annotations

from html import escape

from .models import Resume

TEMPLATES: dict[str, dict[str, str]] = {
    "simple": {"font": "Georgia, 'Times New Roman', serif", "accent": "#111111", "rule": "1px solid #111"},
    "modern": {"font": "'Helvetica Neue', Arial, sans-serif", "accent": "#1f4e79", "rule": "2px solid #1f4e79"},
    "compact": {"font": "Arial, sans-serif", "accent": "#222222", "rule": "1px solid #999"},
}


def _section(title: str, body: str, t: dict[str, str]) -> str:
    return (f'<section><h2 style="color:{t["accent"]};border-bottom:{t["rule"]}">'
            f"{escape(title)}</h2>{body}</section>")


def render_html(resume: Resume, template: str = "simple") -> str:
    t = TEMPLATES.get(template, TEMPLATES["simple"])
    size = "10pt" if template == "compact" else "11pt"
    c = resume.contact
    contact_line = " &middot; ".join(
        escape(x) for x in (c.email, c.phone, c.location, c.linkedin, c.website) if x)
    parts = [f"<header><h1>{escape(c.name)}</h1><p>{contact_line}</p></header>"]

    if resume.summary:
        parts.append(_section("Summary", f"<p>{escape(resume.summary)}</p>", t))
    if resume.experience:
        roles = []
        for r in resume.experience:
            bullets = "".join(f"<li>{escape(b)}</li>" for b in r.bullets)
            where = escape(r.company) + (f", {escape(r.location)}" if r.location else "")
            roles.append(
                f'<div class="role"><div class="row"><strong>{escape(r.title)}</strong>'
                f"<span>{escape(r.start)} &ndash; {escape(r.end)}</span></div>"
                f"<div>{where}</div><ul>{bullets}</ul></div>")
        parts.append(_section("Experience", "".join(roles), t))
    if resume.projects:
        items = "".join(f"<li><strong>{escape(p.name)}</strong>: {escape(p.description)}</li>"
                        for p in resume.projects)
        parts.append(_section("Projects", f"<ul>{items}</ul>", t))
    if resume.education:
        items = "".join(
            f'<div class="row"><span><strong>{escape(e.degree)}</strong>, {escape(e.school)}</span>'
            f"<span>{escape(e.year or '')}</span></div>" for e in resume.education)
        parts.append(_section("Education", items, t))
    if resume.skills:
        parts.append(_section("Skills", f"<p>{escape(', '.join(resume.skills))}</p>", t))
    if resume.certifications:
        items = "".join(f"<li>{escape(x)}</li>" for x in resume.certifications)
        parts.append(_section("Certifications", f"<ul>{items}</ul>", t))

    css = (f"body{{font-family:{t['font']};font-size:{size};line-height:1.35;color:#111;"
           "max-width:780px;margin:32px auto;padding:0 24px}}"
           "h1{margin:0;font-size:22pt}header p{margin:4px 0 12px}"
           "h2{font-size:12pt;text-transform:uppercase;letter-spacing:.05em;margin:16px 0 6px;padding-bottom:2px}"
           ".row{display:flex;justify-content:space-between;gap:12px}"
           ".role{margin-bottom:10px}ul{margin:4px 0 0 18px;padding:0}li{margin:2px 0}"
           "@page{size:A4;margin:16mm}"
           "@media print{body{max-width:none;margin:0;padding:0}}")
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f"<title>{escape(c.name)} - Resume</title><style>{css}</style></head>"
            f"<body>{''.join(parts)}</body></html>")
