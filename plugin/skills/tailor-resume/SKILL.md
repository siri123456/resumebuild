---
name: tailor-resume
description: Tailor the user's resume to a specific job description - find missing keywords, rewrite bullets to match, and save a job-specific version. Use when the user shares a job post or link and wants their resume adapted for it.
---

# Tailor a resume to a job

Uses the ResumeBuild tools. Work through the steps in order.

1. **Get both inputs.** The resume (a saved one via `list_resumes` / `get_resume`, or pasted text) and the full job description. If either is missing, ask for it.
2. **Baseline.** Call `score_resume` with the resume text and job description. Tell the user the score, the grade and the top 3 issues in one short paragraph.
3. **Keywords.** From the `keywords.missing` list, show which ones the user could honestly claim. Ask which ones are true for them. Never add a skill, tool, employer, title, date or number the user has not confirmed.
4. **Rewrite.** For the confirmed keywords and the weakest bullets:
   - Start each bullet with a strong action verb.
   - Show impact with a number (%, time, money, scale) when the user can supply one. If they can't, ask, or leave the number out. Do not invent one.
   - Keep each bullet to 8-30 words, with no first person and no clichés ("responsible for", "team player").
   - Fit keywords in naturally. Don't stuff the same word into several bullets.
5. **Re-score.** Call `score_resume` again on the rewritten text and show the before and after scores.
6. **Save.** With the user's OK, call `save_resume` with a new version labelled after the role, for example `"Lead SDET - Acme"`. Leave their base resume unchanged.
7. **Offer a render.** Offer `render_resume` with a template (`list_templates`).

Keep messages short. Show changed bullets as before → after.
