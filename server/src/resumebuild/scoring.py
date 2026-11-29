"""Resume score (0-100) with a category breakdown and actionable issues.

Categories and weights:
    content         30  - action verbs, quantified impact, bullet length
    format          20  - core sections, length, contact details
    optimization    30  - keyword match against a job description
    best_practices  20  - no first person, no cliches, dates present
"""

from __future__ import annotations

import re

from .keywords import match_keywords
from .parser import ParsedResume, parse_resume

ACTION_VERBS: frozenset[str] = frozenset(
    """achieved accelerated architected automated built championed coached collaborated created
    cut decreased delivered designed developed directed drove eliminated enabled engineered
    established expanded generated grew guided handled headed implemented improved increased
    initiated launched led managed mentored migrated optimized orchestrated owned pioneered
    planned produced reduced redesigned refactored resolved revamped saved scaled shipped
    simplified spearheaded streamlined strengthened supervised trained transformed tested
    validated wrote analyzed authored defined drafted executed facilitated identified integrated
    maintained negotiated organized presented prioritized published recruited secured""".split()
)

CLICHES: tuple[str, ...] = (
    "responsible for", "hardworking", "hard-working", "team player", "go-getter",
    "detail-oriented", "detail oriented", "self-starter", "think outside the box",
    "results-driven", "synergy", "duties included", "worked on", "helped with",
)

FIRST_PERSON_RE = re.compile(r"\b(i|me|my|mine|myself)\b", re.I)
METRIC_RE = re.compile(r"\d|%|\$|₹|€|£")


def _grade(score: int) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 50:
        return "Needs improvement"
    return "Weak"


def _score_content(p: ParsedResume, issues: list[dict]) -> int:
    bullets = p.bullets
    if not bullets:
        issues.append({"category": "content", "severity": "high",
                       "message": "No bullet points found. Describe each role with 3-6 bullets."})
        return 5
    n = len(bullets)
    verb_hits = sum(1 for b in bullets if b.split()[0].lower().strip(",.") in ACTION_VERBS)
    metric_hits = sum(1 for b in bullets if METRIC_RE.search(b))
    good_len = sum(1 for b in bullets if 8 <= len(b.split()) <= 30)

    verb_ratio, metric_ratio, len_ratio = verb_hits / n, metric_hits / n, good_len / n
    if verb_ratio < 0.7:
        issues.append({"category": "content", "severity": "medium",
                       "message": f"Only {verb_hits}/{n} bullets start with a strong action verb."})
    if metric_ratio < 0.5:
        issues.append({"category": "content", "severity": "high",
                       "message": f"Only {metric_hits}/{n} bullets show measurable impact (numbers, %, money)."})
    if len_ratio < 0.7:
        issues.append({"category": "content", "severity": "low",
                       "message": "Keep bullets between 8 and 30 words."})
    return round(12 * verb_ratio + 12 * metric_ratio + 6 * len_ratio)


def _score_format(p: ParsedResume, issues: list[dict]) -> int:
    score = 0
    for section in ("experience", "education", "skills"):
        if section in p.sections:
            score += 4
        else:
            issues.append({"category": "format", "severity": "high",
                           "message": f"Missing a clear '{section.title()}' section heading."})
    wc = p.word_count
    if 250 <= wc <= 900:
        score += 4
    else:
        issues.append({"category": "format", "severity": "medium",
                       "message": f"Resume is {wc} words; aim for 250-900 (1-2 pages)."})
    if p.email and p.phone:
        score += 4
    else:
        issues.append({"category": "format", "severity": "high",
                       "message": "Add both an email address and a phone number."})
    return score


def _score_optimization(p: ParsedResume, job_description: str | None,
                        issues: list[dict]) -> tuple[int, dict | None]:
    if not job_description or not job_description.strip():
        issues.append({"category": "optimization", "severity": "low",
                       "message": "Add a job description to get a keyword match score."})
        return 15, None
    km = match_keywords(p.text, job_description)
    if km["missing"]:
        issues.append({"category": "optimization", "severity": "high" if km["match_percent"] < 50 else "medium",
                       "message": "Missing job keywords: " + ", ".join(km["missing"][:10])})
    return round(30 * km["match_percent"] / 100), km


def _score_best_practices(p: ParsedResume, issues: list[dict]) -> int:
    score = 20
    # Skip only the first line (the name); unstructured resumes keep everything in "header".
    body = "\n".join(p.text.strip().splitlines()[1:])
    if FIRST_PERSON_RE.search(body):
        score -= 6
        issues.append({"category": "best_practices", "severity": "medium",
                       "message": "Avoid first-person words (I, me, my)."})
    lower = p.text.lower()
    found = [c for c in CLICHES if c in lower]
    if found:
        score -= min(8, 3 * len(found))
        issues.append({"category": "best_practices", "severity": "medium",
                       "message": "Replace weak phrases: " + ", ".join(found)})
    if not p.has_dates:
        score -= 6
        issues.append({"category": "best_practices", "severity": "medium",
                       "message": "Add dates (e.g. 'Jan 2022 - Present') to each role."})
    return max(score, 0)


def score_resume(resume_text: str, job_description: str | None = None) -> dict:
    """Score a resume and explain how to improve it."""
    p = parse_resume(resume_text)
    issues: list[dict] = []
    content = _score_content(p, issues)
    fmt = _score_format(p, issues)
    optimization, km = _score_optimization(p, job_description, issues)
    best = _score_best_practices(p, issues)
    total = content + fmt + optimization + best

    order = {"high": 0, "medium": 1, "low": 2}
    issues.sort(key=lambda i: order[i["severity"]])
    result = {
        "score": total,
        "grade": _grade(total),
        "breakdown": {
            "content": {"score": content, "max": 30},
            "format": {"score": fmt, "max": 20},
            "optimization": {"score": optimization, "max": 30},
            "best_practices": {"score": best, "max": 20},
        },
        "issues": issues,
        "stats": {"words": p.word_count, "bullets": len(p.bullets),
                  "sections": sorted(k for k in p.sections if k != "header")},
    }
    if km:
        result["keywords"] = km
    return result
