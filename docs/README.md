# TalentFlow

TalentFlow is a local, single-user job search command center built for a Talent
Acquisition professional. It scrapes remote TA/recruiting roles from a dozen job
boards, lets you triage results, auto-applies via Playwright where possible, and
tracks every application from "Applied" through to "Offer".

## Features

- **Smart title expansion** - seed job titles are expanded into a broader set of
  recruiter-related titles using the Claude API, streamed live in Settings.
- **Multi-board scraping** - RemoteOK, We Work Remotely, Greenhouse, Lever, and
  Google Jobs are scraped via reliable public APIs/feeds. LinkedIn, Indeed,
  ZipRecruiter, Glassdoor, Wellfound, FlexJobs, and Jobright.ai are scraped
  best-effort (see [PLAYWRIGHT_NOTES.md](PLAYWRIGHT_NOTES.md) for ToS risks).
- **Remote-only filter** - hybrid/onsite/relocation-required postings are
  filtered out before they ever reach the UI.
- **Live scrape progress** - a Server-Sent-Events stream reports per-board
  status as the scrape runs, with 4-hour result caching.
- **Job triage** - each result card supports Apply via Playwright, Open Link,
  Save for Later, and Skip, with filtering/sorting by board, date, salary,
  and keyword.
- **Saved Jobs queue** - bulk "Remove Selected" and "Archive All Older Than 7
  Days" actions.
- **Application tracker** - full pipeline (Applied -> Phone Screen -> Interview
  -> Offer / Rejected / Withdrew), color-coded rows, and CSV export.
- **Playwright auto-apply** - a visible browser window walks through
  LinkedIn Easy Apply, Indeed Apply, Greenhouse, Lever, and Workday forms
  (plus a generic fallback), pausing to ask you anything it can't answer.
- **Dashboard** - scrape stats, application velocity, a status breakdown
  donut chart, top companies, and an application streak counter.

## Setup

### Prerequisites

- Python 3.12+
- Node.js 18+
- An Anthropic API key (for title expansion)

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
copy ..\.env.example .env   # then edit .env and add ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000` and serves interactive docs at `/docs`.
SQLite tables are created automatically on first startup (`talentflow.db`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173` and proxies `/api` and `/screenshots`
to the backend.

## Configuration

All secrets and machine-specific settings live in `backend/.env` (gitignored).
See `.env.example` for the full list of variables:

- `ANTHROPIC_API_KEY` - required for title expansion
- `ANTHROPIC_MODEL` - defaults to `claude-sonnet-4-6`
- `DATABASE_URL` - defaults to `sqlite:///./talentflow.db`
- `SEARCH_CACHE_HOURS` - how long scrape results are cached per board (default 4)
- `FRONTEND_ORIGIN` - CORS origin for the Vite dev server

## Project structure

See [ARCHITECTURE.md](ARCHITECTURE.md) for a full breakdown of the backend and
frontend layout.

## Risks and disclosures

Several scrapers and auto-apply handlers interact with sites (LinkedIn, Indeed,
Glassdoor, ZipRecruiter, Wellfound, FlexJobs, Jobright, Workday) whose Terms of
Service prohibit automation. Read [PLAYWRIGHT_NOTES.md](PLAYWRIGHT_NOTES.md)
before relying on those boards/handlers.

## Roadmap

See [ROADMAP.md](ROADMAP.md). For a history of changes, see
[CHANGELOG.md](CHANGELOG.md) and [DEVLOG.md](DEVLOG.md).
