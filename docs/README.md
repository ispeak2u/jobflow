# TalentFlow

TalentFlow is a local, single-user job search command center built for a Talent
Acquisition professional. It finds remote TA/recruiting roles via legitimate
job search APIs, lets you triage results, auto-applies via Playwright where
possible, and tracks every application from "Applied" through to "Offer".

## Features

- **Smart title expansion** - seed job titles are expanded into a broader set of
  recruiter-related titles using the Claude API, streamed live in Settings.
- **API-based job search** - JSearch (RapidAPI) aggregates LinkedIn, Indeed,
  Glassdoor, ZipRecruiter, and more; RemoteOK and We Work Remotely's RSS feed
  add additional remote TA/HR listings. See
  [PLAYWRIGHT_NOTES.md](PLAYWRIGHT_NOTES.md) for source details.
- **Remote-only filter** - hybrid/onsite/relocation-required postings are
  filtered out before they ever reach the UI.
- **Live search progress** - a Server-Sent-Events stream reports per-source
  status as the search runs, with 4-hour result caching.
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
- `RAPIDAPI_KEY` - required for JSearch job search
- `JSEARCH_BASE_URL` - defaults to `https://jsearch.p.rapidapi.com`
- `DATABASE_URL` - defaults to `sqlite:///./talentflow.db`
- `SEARCH_CACHE_HOURS` - how long search results are cached per source (default 4)
- `FRONTEND_ORIGIN` - CORS origin for the Vite dev server

## Project structure

See [ARCHITECTURE.md](ARCHITECTURE.md) for a full breakdown of the backend and
frontend layout.

## Risks and disclosures

Auto-apply handlers (LinkedIn, Indeed, Greenhouse, Lever, Workday) interact
with sites whose Terms of Service may restrict automation. Read
[PLAYWRIGHT_NOTES.md](PLAYWRIGHT_NOTES.md) before relying on those handlers.
Job search itself uses only licensed/public APIs and feeds.

## Roadmap

See [ROADMAP.md](ROADMAP.md). For a history of changes, see
[CHANGELOG.md](CHANGELOG.md) and [DEVLOG.md](DEVLOG.md).
