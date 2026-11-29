# ResumeBuild

An AI resume builder delivered as an **MCP server**. It works inside Claude and ChatGPT and helps users score, tailor and format their resumes for each job.

- **Score:** 0-100 with a breakdown (content, format, ATS optimization, best practices) and prioritised fixes
- **Keyword targeting:** compare a resume to a job description and see which keywords are present or missing
- **Versions:** keep a base resume plus a tailored version for every application
- **Templates:** clean, single-column, ATS-friendly layouts, exported as HTML or PDF

The roadmap is in [`CHECKLIST.md`](CHECKLIST.md) and the product brief is in [`docs/PRODUCT.md`](docs/PRODUCT.md).

## Repo layout
```
resumebuild/
├── server/                 # the MCP server (Python)
│   ├── src/resumebuild/
│   │   ├── server.py       # MCP tools
│   │   ├── scoring.py      # resume score engine
│   │   ├── keywords.py     # job keyword extraction + matching
│   │   ├── parser.py       # plain-text resume parsing
│   │   ├── models.py       # structured resume model
│   │   ├── render.py       # HTML templates
│   │   ├── pdf.py          # PDF export + "application ready" check
│   │   ├── files.py        # generated files + expiring download links
│   │   └── storage.py      # saved resumes (JSON for now)
│   └── tests/
├── plugin/                 # Claude plugin bundle (skills + connector)
│   ├── .claude-plugin/plugin.json
│   ├── .mcp.json
│   └── skills/{tailor-resume,resume-review}/SKILL.md
├── docs/PRODUCT.md
└── CHECKLIST.md
```

## Run it locally
```bash
# PDF export uses WeasyPrint, which needs Pango (Debian/Ubuntu shown; macOS: brew install pango)
sudo apt-get install -y libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0

cd server
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

pytest                       # run tests
resumebuild                  # MCP server on http://127.0.0.1:8000/mcp
resumebuild --stdio          # or stdio, for local desktop testing
```

Inspect it with the MCP Inspector:
```bash
npx @modelcontextprotocol/inspector
# Transport: Streamable HTTP, URL: http://localhost:8000/mcp
```

Environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `HOST` / `PORT` | `127.0.0.1` / `8000` | HTTP bind address |
| `RESUMEBUILD_DATA_DIR` | `.data` | where saved resumes are stored (dev only) |
| `RESUMEBUILD_USER` | `local` | dev user id. Replaced by OAuth in Phase 3 |
| `RESUMEBUILD_PUBLIC_URL` | `http://HOST:PORT` | base URL used in PDF download links |
| `RESUMEBUILD_SECRET` | random per process | signs download links. **Set it when deployed**, or links break on restart |
| `RESUMEBUILD_LINK_TTL` | `3600` | seconds a download link stays valid |

## Tools
| Tool | What it does |
|---|---|
| `score_resume(resume_text, job_description?)` | Score plus breakdown plus issues |
| `match_job_keywords(resume_text, job_description)` | Matched and missing keywords |
| `save_resume(resume, resume_id?, label?)` | Save a new version or update one |
| `list_resumes()` / `get_resume(id)` | Browse saved versions |
| `delete_resume(id)` | Delete a version |
| `list_templates()` / `render_resume(id, template)` | Render as HTML |
| `export_pdf(id, template)` | PDF with an expiring download link, page count and an "application ready" check |

Requires Python 3.11+ and `mcp>=2.3` (the v2 SDK, where `FastMCP` is now `MCPServer`).
