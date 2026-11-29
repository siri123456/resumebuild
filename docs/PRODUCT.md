# ResumeBuild: product brief

## One line
An AI resume builder that lives inside Claude and ChatGPT. It scores your resume, tailors it to each job, keeps every version, and exports clean, ATS-friendly templates.

## Reference: Rezi (rezi.ai)
What Rezi offers, and what we take from it:

| Rezi feature | What it does | ResumeBuild plan |
|---|---|---|
| Rezi Score | 0-100 score split into Content, Format, Optimization, Best Practices and Application Ready | `score_resume` with 4 categories ✅ (v0.1). Application Ready checks run on `export_pdf` ✅ |
| Keyword targeting | Compares the resume to a job description: keywords present vs missing, accept/skip each one | `match_job_keywords` ✅. Accept/skip runs in the `tailor-resume` skill ✅ |
| ATS simulation | Shows parsed fields and a qualification match % | Parser ✅. "How an ATS sees you" view is Phase 4 |
| AI writer / bullet generator | Writes summaries and bullets | Claude/ChatGPT writes, guided by our skills ✅ |
| 18 templates | ATS-friendly layouts with font, spacing and colour options | 3 templates ✅ (simple, modern, compact). More in Phase 4 |
| PDF / DOCX export | Download | HTML ✅. PDF ✅ (v0.2, `export_pdf`). DOCX in Phase 4 |
| Cover letter generator | Personalised cover letters | Phase 4 (skill plus a saved cover letter) |
| AI interview practice | Questions based on the resume, with scores | Phase 6 |
| Job search / tracker | Job board and application tracking | Phase 6 |
| **Resume MCP** | Rezi already offers an MCP for Claude, Codex and ChatGPT | We compete here. See positioning below |
| Pricing | Free (1 resume, 3 PDFs) · Pro $29/mo · Lifetime $149 | See pricing below |

## Positioning (why us)
1. **MCP-first, not web-first.** The whole experience is designed for chat: no web editor to learn, just "tailor my resume for this job."
2. **Honest by design.** Every skill refuses to invent metrics, tools or experience. That's a trust story recruiters and users both value.
3. **Priced for India and other emerging markets.** INR pricing via Razorpay, well below $29/month.
4. **Built by a QA lead.** Scoring rules are tested and transparent ("here's exactly why you lost 6 points").
5. **Version history per job.** One base resume, with a tailored version for every application.

## Pricing (first draft, to be validated)
| Plan | Price | Includes |
|---|---|---|
| Free | ₹0 | 1 saved resume, 5 scores/month, 1 template |
| Pro | ₹299/mo (≈$4) | Unlimited resumes, scores and keyword matching; all templates; PDF |
| Pro yearly | ₹1,999/yr | Same as Pro |

## Target users
- Primary: job seekers in tech (engineers, QA/SDET, PMs, designers) who already use Claude or ChatGPT.
- Secondary: freshers and campus placements, career switchers.
- Later: bootcamps and colleges (bulk licences), recruiters.

## Tools (MCP surface)
| Tool | Type | Status |
|---|---|---|
| `score_resume` | read-only | ✅ |
| `match_job_keywords` | read-only | ✅ |
| `save_resume` / `list_resumes` / `get_resume` | write / read | ✅ |
| `delete_resume` | destructive | ✅ |
| `list_templates` / `render_resume` (HTML) | read-only | ✅ |
| `export_pdf` | read-only | ✅ |
| `ats_preview` | read-only | Phase 4 |
| `save_cover_letter` | write | Phase 4 |
| `account_status` (plan and usage left) | read-only | Phase 3 |
