"""Job-description keyword extraction and matching (keyword targeting)."""

from __future__ import annotations

import re
from collections import Counter

# Multi-word and special-character skills that plain tokenising would break.
KNOWN_SKILLS: tuple[str, ...] = (
    "machine learning", "deep learning", "data analysis", "project management",
    "product management", "stakeholder management", "test automation", "ci/cd",
    "rest api", "rest apis", "unit testing", "api testing", "performance testing",
    "a/b testing", "node.js", "react native", "next.js", "c++", "c#", ".net",
    "google cloud", "power bi", "agile", "scrum", "kubernetes", "docker", "aws",
    "azure", "gcp", "python", "java", "javascript", "typescript", "sql", "nosql",
    "playwright", "selenium", "cypress", "appium", "jmeter", "postman", "jenkins",
    "github actions", "git", "jira", "figma", "tableau", "excel", "salesforce",
    "seo", "sem", "crm", "llm", "llms", "genai", "prompt engineering", "mcp",
    "graphql", "microservices", "kafka", "redis", "postgresql", "mongodb",
    "terraform", "linux", "go", "rust", "swift", "kotlin", "flutter", "django",
    "fastapi", "spring boot", "pandas", "pytorch", "tensorflow", "leadership",
    "mentoring", "communication", "budgeting", "forecasting", "negotiation",
)

STOPWORDS: frozenset[str] = frozenset(
    """a about above across after again against all also am an and any are as at be because been
    before being below between both but by can could did do does doing during each etc few for
    from further had has have having he her here hers him his how i if in into is it its itself
    just let me more most must my no nor not of off on once only or other our ours out over own
    per plus preferred required requirements responsibilities role same she should so some such
    than that the their them then there these they this those through to too under until up us
    very via was we were what when where which while who whom why will with within without work
    working would you your years year experience strong ability able team teams including include
    looking join company candidate ideal using use used new build building help across based
    good great well knowledge understanding skills skill excellent proven plus must nice""".split()
)

WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9+#./-]*[a-zA-Z0-9+#]|[a-zA-Z]")


def _normalise(text: str) -> str:
    return " " + re.sub(r"\s+", " ", text.lower()) + " "


def _contains(haystack_norm: str, term: str) -> bool:
    pattern = r"(?<![a-z0-9])" + re.escape(term.lower()) + r"(?![a-z0-9])"
    return re.search(pattern, haystack_norm) is not None


def extract_keywords(job_description: str, limit: int = 25) -> list[str]:
    """Return the most important keywords from a job description, best first."""
    norm = _normalise(job_description)
    found: list[str] = [s for s in KNOWN_SKILLS if _contains(norm, s)]

    tokens = [t.lower().strip(".-/") for t in WORD_RE.findall(job_description)]
    counts = Counter(t for t in tokens if len(t) > 2 and t not in STOPWORDS and not t.isdigit())
    covered = " ".join(found)
    for word, n in counts.most_common():
        if len(found) >= limit:
            break
        if n < 2 or word in covered:
            continue
        found.append(word)
    return found[:limit]


def match_keywords(resume_text: str, job_description: str, limit: int = 25) -> dict:
    """Compare a resume to a job description: which keywords are present or missing."""
    keywords = extract_keywords(job_description, limit=limit)
    norm = _normalise(resume_text)
    matched = [k for k in keywords if _contains(norm, k)]
    missing = [k for k in keywords if k not in matched]
    pct = round(100 * len(matched) / len(keywords)) if keywords else 0
    return {"match_percent": pct, "matched": matched, "missing": missing, "keywords": keywords}
