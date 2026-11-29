# ResumeBuild: launch checklist

Start to finish: idea → working MCP → paid product → listed in the Claude and ChatGPT directories.
Tick items as you go. ✅ = done in the initial scaffold.

---

## Phase 0: Idea and validation
- [x] Pick the product: AI resume builder delivered as an MCP (reference: rezi.ai)
- [x] Write the product brief → `docs/PRODUCT.md`
- [ ] Try Rezi (free plan and its Resume MCP) and note 5 things you'd do better
- [ ] Talk to 10 job seekers (friends, juniors, LinkedIn). Ask what they hate about tailoring resumes
- [ ] Confirm pricing: would they pay ₹299/month? Get 3 people to say "I'd pay"
- [ ] Pick a name and check domain + GitHub + trademark availability
- [ ] Buy the domain

## Phase 1: Core MCP server (local) ✅ scaffolded
- [x] Repo structure (`server/`, `plugin/`, `docs/`)
- [x] Resume parser: sections, contacts, bullets, dates
- [x] Scoring engine: 0-100 across content / format / optimization / best practices
- [x] Keyword extraction and matching against a job description
- [x] Structured resume model (contact, experience, education, skills, projects)
- [x] Storage (local JSON per user)
- [x] HTML rendering with 3 ATS-friendly templates
- [x] MCP server exposing 8 tools with read-only / destructive annotations
- [x] Unit tests (9 passing) + live HTTP smoke test (now automated in `tests/test_http.py`)
- [x] Push to GitHub (`git remote add origin … && git push -u origin main`)
- [ ] Turn on GitHub Actions CI (workflow already in `.github/workflows/ci.yml`)
  - Actions is on, but the first run on `main` failed (pip couldn't read `../README.md`). Fixed on the `claude/resumebuild-phase-1-2-yvkfb3` branch; tick this once CI is green on `main`
- [ ] Test with **MCP Inspector**: `npx @modelcontextprotocol/inspector` → connect to `http://localhost:8000/mcp`
- [ ] Tune scoring with 20 real resumes (good and bad). Adjust weights until the scores feel right

## Phase 2: Make it useful end to end
- [x] `export_pdf` tool (HTML → PDF with WeasyPrint or Playwright), returning a download link
- [ ] Store generated files (S3 / Cloudflare R2 / Supabase Storage) with expiring links
  - [x] Local-disk backend with HMAC-signed expiring links (`files.py`, `/files/<token>`)
  - [ ] Cloud bucket backend + lifecycle rule to delete old files
- [ ] `import_resume` from a PDF/DOCX upload (text extraction)
- [x] Add a "Application ready" check: file name, page count, no images or tables in content
- [ ] Improve the keyword list: role-based skill dictionaries (SDET, SWE, PM, data, design, marketing)
- [ ] Add prompts/skills for: summary writer, bullet rewriter, cover letter

## Phase 3: Accounts, database, payments
- [ ] Database: Postgres (Supabase / Neon) to replace the JSON storage. Keep the same `storage.py` interface
- [ ] **OAuth 2.1 login** on the MCP server (required for a directory listing that knows the user)
  - [ ] Pick an auth provider (Auth0 / Clerk / Supabase Auth / WorkOS) that supports MCP OAuth
  - [ ] Replace `_current_user()` with the user id from the verified token
- [ ] Plans and usage limits in the database (free: 5 scores/month)
- [ ] `account_status` tool. When the limit is hit, return a friendly "upgrade" message with a link
- [ ] Payments: Razorpay (India) and/or Stripe (international) with a checkout page and webhooks
- [ ] Simple website: landing page, pricing, login, billing, "Add to Claude" and "Add to ChatGPT" buttons

## Phase 4: Feature parity (the Rezi-like layer)
- [ ] 8-10 templates, with font, size, spacing and accent colour options
- [ ] `ats_preview`: show how an ATS reads the resume (parsed fields)
- [ ] DOCX export
- [ ] Cover letters: generate, save and render
- [ ] MCP App UI (interactive score card / template picker inside the chat)
- [ ] Resume examples library by role (for SEO on the website too)

## Phase 5: Production readiness
- [ ] Host the server (Render / Railway / Fly.io / Cloud Run) behind HTTPS at `https://mcp.YOUR_DOMAIN/mcp`
- [ ] Set `HOST=0.0.0.0` and configure allowed origins / transport security
- [ ] Rate limiting and request size limits
- [ ] Logging, error tracking (Sentry) and uptime monitoring
- [ ] Security pass: input validation, no secrets in the repo, dependency scanning
- [ ] **Privacy policy** and **terms of service** pages (resumes are personal data, and directory review checks for these)
- [ ] Data deletion: users can delete all their data (account settings and `delete_resume`)
- [ ] Support email and a docs / FAQ page
- [ ] Load-test the score and render tools
- [ ] Test in Claude as a **custom connector** (Settings → Connectors → add your URL)
- [ ] Test in ChatGPT with **Developer Mode**

## Phase 6: Submit to directories
**Claude**
- [ ] Make the GitHub repo public (required for plugin bundles)
- [ ] Update `plugin/.mcp.json` with the production URL and `plugin.json` with the repo URL
- [ ] Read the connector review criteria and fix anything missing (tool annotations ✅, auth, privacy policy)
- [ ] Submit the **MCP connector**: claude.ai/directory/manage → Submit new → MCP connector
- [ ] Submit the **plugin bundle** (skills + connector) from the GitHub repo → pair it with the connector
- [ ] Respond to review feedback, then publish

**ChatGPT**
- [ ] Read the app submission guidelines
- [ ] Verify your developer account on the OpenAI Developer Platform
- [ ] Submit the same MCP server as an Apps SDK app (add a widget UI later for a better listing)
- [ ] Respond to review feedback, then publish

## Phase 7: Launch and growth
- [ ] Launch post on LinkedIn: your story as a QA lead building an honest resume tool
- [ ] Post on Product Hunt, Reddit (r/resumes, r/developersIndia), X and dev communities
- [ ] Reach out to college placement cells and bootcamps
- [ ] Offer a launch discount for the first 100 users
- [ ] Add analytics: installs (directory dashboards), sign-ups, free → paid conversion
- [ ] Collect testimonials (with permission) for the website

## Phase 8: Grow the product
- [ ] AI interview practice from the resume
- [ ] Job tracker (applications per tailored resume version)
- [ ] LinkedIn profile optimiser
- [ ] Team / college plan with bulk licences
- [ ] Review metrics monthly: activation, retention, conversion, churn
