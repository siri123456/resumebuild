---
name: resume-review
description: Review a resume and give a scored, prioritised list of fixes (content, format, ATS optimisation, best practices). Use when the user asks to check, review, rate or improve their resume without a specific job in mind.
---

# Review a resume

1. Get the resume: a saved one (`list_resumes` → `get_resume`), or pasted text.
2. Call `score_resume`. If the user mentions a target role, ask for a sample job description and pass it in.
3. Reply in this shape:
   - **Score:** `<score>/100 (<grade>)` and one line on the biggest strength.
   - **Fix first:** the high-severity issues, each with a concrete rewrite example taken from *their* resume.
   - **Then:** the medium and low issues, one line each.
4. Offer to rewrite the weakest 3 bullets. Follow the honesty rule: never invent metrics, tools or experience. Ask for the real numbers.
5. If they accept, re-score and offer `save_resume`.
