import asyncio

import pytest

from resumebuild import storage
from resumebuild.keywords import extract_keywords, match_keywords
from resumebuild.models import Contact, Resume, Role
from resumebuild.parser import parse_resume
from resumebuild.render import render_html
from resumebuild.scoring import score_resume

STRONG = """Asha Rao
asha.rao@example.com | +91 98765 43210 | Bengaluru | linkedin.com/in/asharao

Summary
QA lead with 8 years building test automation for SaaS platforms.

Experience
Lead SDET, Acme Cloud (Jan 2022 - Present)
- Led a team of 6 SDETs and cut regression time by 70% with Playwright and GitHub Actions
- Built an API testing framework in Python covering 1,200 endpoints across 14 microservices
- Reduced production escapes by 45% by introducing contract tests into the CI/CD pipeline
Senior QA Engineer, Fintech Co (Jun 2018 - Dec 2021)
- Automated 900 regression cases with Selenium and Java, saving 30 hours per release
- Designed performance testing suites in JMeter that supported 3x traffic growth

Education
MBA, Marketing, Example University 2018
B.Tech, Computer Science, Example Institute 2014

Skills
Playwright, Selenium, Python, Java, API testing, CI/CD, GitHub Actions, JMeter, Jira, SQL
"""

WEAK = """Ravi
I am a hardworking team player.
Work
Responsible for testing.
"""

JD = """We are hiring a Lead SDET. You will own test automation strategy using Playwright
and Python, build CI/CD quality gates in GitHub Actions, and run performance testing.
Experience with Kubernetes and Docker is required. Mentoring engineers is a must.
Kubernetes experience for test environments. Docker based test runners."""


def test_parser_finds_sections_and_contacts():
    p = parse_resume(STRONG)
    assert {"summary", "experience", "education", "skills"} <= set(p.sections)
    assert p.email == "asha.rao@example.com"
    assert p.phone and p.has_dates
    assert len(p.bullets) == 5


def test_strong_resume_beats_weak_resume():
    strong, weak = score_resume(STRONG), score_resume(WEAK)
    assert strong["score"] >= 70
    assert weak["score"] < 40
    assert strong["score"] > weak["score"]
    assert all(0 <= v["score"] <= v["max"] for v in strong["breakdown"].values())


def test_weak_resume_issues_are_actionable():
    messages = " ".join(i["message"] for i in score_resume(WEAK)["issues"])
    assert "bullet" in messages.lower()
    assert "first-person" in messages
    assert "hardworking" in messages and "responsible for" in messages


def test_keywords_found_and_missing():
    kws = extract_keywords(JD)
    assert "playwright" in kws and "kubernetes" in kws and "ci/cd" in kws
    km = match_keywords(STRONG, JD)
    assert "playwright" in km["matched"]
    assert "kubernetes" in km["missing"] and "docker" in km["missing"]
    assert 0 < km["match_percent"] < 100


def test_job_description_adds_keyword_section():
    result = score_resume(STRONG, JD)
    assert "keywords" in result
    assert any("kubernetes" in i["message"] for i in result["issues"])


def _resume() -> Resume:
    return Resume(
        contact=Contact(name="Asha <Rao>", email="asha@example.com"),
        experience=[Role(title="Lead SDET", company="Acme", start="Jan 2022",
                         bullets=["Cut regression time by 70%"])],
        skills=["Playwright", "Python"],
    )


def test_render_escapes_html():
    html = render_html(_resume(), "modern")
    assert "Asha &lt;Rao&gt;" in html and "<Rao>" not in html
    assert "Cut regression time by 70%" in html


def test_storage_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    saved = storage.save_resume("u1", _resume(), label="Base")
    assert storage.list_resumes("u1")[0]["label"] == "Base"
    assert storage.get_resume("u1", saved["id"]).skills == ["Playwright", "Python"]
    assert storage.list_resumes("u2") == []
    assert storage.delete_resume("u1", saved["id"]) is True
    with pytest.raises(ValueError):
        storage.list_resumes("../etc")


def test_mcp_tools_registered_with_annotations():
    from resumebuild.server import mcp

    tools = {t.name: t for t in asyncio.run(mcp.list_tools())}
    assert {"score_resume", "match_job_keywords", "save_resume", "list_resumes",
            "get_resume", "delete_resume", "list_templates", "render_resume"} <= set(tools)
    assert tools["score_resume"].annotations.read_only_hint is True
    assert tools["delete_resume"].annotations.destructive_hint is True


def test_mcp_call_score_tool():
    from resumebuild.server import mcp

    result = asyncio.run(mcp.call_tool("score_resume", {"resume_text": STRONG}))
    assert not getattr(result, "is_error", False)
