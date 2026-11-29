"""Structured resume data model shared by storage, rendering and tools."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Contact(BaseModel):
    name: str
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    linkedin: str | None = None
    website: str | None = None


class Role(BaseModel):
    title: str
    company: str
    location: str | None = None
    start: str = Field(description="e.g. 'Jan 2022'")
    end: str = Field(default="Present")
    bullets: list[str] = Field(default_factory=list)


class Education(BaseModel):
    degree: str
    school: str
    year: str | None = None
    details: str | None = None


class Project(BaseModel):
    name: str
    description: str
    link: str | None = None


class Resume(BaseModel):
    contact: Contact
    summary: str | None = None
    experience: list[Role] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)

    def to_text(self) -> str:
        """Plain-text form, used for scoring and keyword matching."""
        c = self.contact
        lines = [c.name, " | ".join(x for x in (c.email, c.phone, c.location, c.linkedin, c.website) if x)]
        if self.summary:
            lines += ["", "Summary", self.summary]
        if self.experience:
            lines += ["", "Experience"]
            for r in self.experience:
                lines.append(f"{r.title}, {r.company} ({r.start} - {r.end})")
                lines += [f"- {b}" for b in r.bullets]
        if self.projects:
            lines += ["", "Projects"]
            lines += [f"- {p.name}: {p.description}" for p in self.projects]
        if self.education:
            lines += ["", "Education"]
            lines += [f"{e.degree}, {e.school} {e.year or ''}".strip() for e in self.education]
        if self.skills:
            lines += ["", "Skills", ", ".join(self.skills)]
        if self.certifications:
            lines += ["", "Certifications"] + self.certifications
        return "\n".join(lines)
