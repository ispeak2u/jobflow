# Devlog

Notes from the initial build, in roughly chronological order.

## 2026-06-13 - Rename TalentFlow -> JobFlow

- Renamed the app from TalentFlow to JobFlow across the frontend (browser
  title, navbar), backend (FastAPI title, User-Agent strings, auto-apply
  prompt text), docs, and scripts.
- Renamed `start_talentflow.bat`/`stop_talentflow.bat` to
  `start_jobflow.bat`/`stop_jobflow.bat`, updating window titles and the
  desktop shortcut launcher to match.
- Renamed the SQLite database to `jobflow.db` (config default, `.env`,
  `.env.example`, docs) and the CSV export filename to
  `jobflow_applications_{date}.csv`.
- Regenerated the desktop icon with "JF" lettering in the same navy color
  scheme and re-ran `create_shortcut.ps1` to refresh the Desktop shortcut.

## Environment setup

- Installed Python 3.12 via winget (the pre-existing `python` on PATH was a
  Windows Store stub).
- Created `backend/.venv`, installed `requirements.txt`, and ran
  `playwright install chromium` to fetch the Chromium binary needed by the
  auto-apply module.

## Backend foundations

- SQLAlchemy 2.0 declarative models with `Mapped`/`mapped_column`, a single
  sync engine/session (appropriate for a single-user local app).
- `UserProfile` is created lazily on first access (`get_or_create_profile`)
  with five seed target titles so Settings has sensible defaults.

## SSE + session lifetime

Both the title-expansion stream and the scrape-progress stream are
`StreamingResponse` generators. Using FastAPI's `Depends(get_db)` inside such
a generator fails because the dependency's session is closed once the route
handler returns, before the generator has finished yielding. Fix: both
generators create and close their own `SessionLocal()`.

## Frontend foundations

- Vite + React 19 + TypeScript + Tailwind v4. Tailwind v4 uses the
  `@tailwindcss/vite` plugin and an `@theme` block in `index.css` instead of
  `tailwind.config.js`/postcss - the custom palette (navy/accent/success/
  warning/danger/app-bg/card) lives there.
- `verbatimModuleSyntax` is on, so type-only imports (`UserProfile`, `Job`,
  etc.) must use `import type { ... }`.
- `eslint-plugin-react-hooks` v6/v7's `react-hooks/set-state-in-effect` rule
  flags the standard `useEffect(() => { reload() }, [reload])` data-fetching
  pattern used throughout the hooks (`useJobs`, `useProfile`, `useDashboard`,
  `useApplications`). Disabled project-wide since there's no external state
  library and the pattern is intentional.

## Scraping

- Reliable scrapers (RemoteOK JSON API, We Work Remotely RSS, Greenhouse and
  Lever public board APIs, Google Jobs HTML scrape) consistently return real
  results.
- Best-effort scrapers (LinkedIn, Indeed, ZipRecruiter, Glassdoor, Wellfound,
  FlexJobs, Jobright) are written defensively - any failure returns `[]`
  rather than raising, so the orchestrator's `/search/run` SSE stream always
  completes even when several boards are blocked by anti-bot measures.
- End-to-end test of `/search/run`: most best-effort boards returned 0 (as
  expected), while RemoteOK/WWR/Greenhouse/Lever/Google/LinkedIn/Indeed all
  completed without error and inserted real jobs.

## Saved Jobs / status tracking

- Added `Job.status_updated_at`, set whenever a job's status changes (save,
  skip, mark-applied, bulk update, archive). Used both to show "Saved X days
  ago" and as the cutoff for "Archive All Older Than 7 Days".
- `POST /jobs/bulk-status` and `POST /jobs/archive-old` use
  `synchronize_session=False` bulk updates for efficiency.

## Applications + CSV

- `GET /applications/export` streams a CSV with a fixed header row even when
  there are zero applications, per spec. Verified with curl against an empty
  database.

## Playwright automation

- `AutomationSession` runs each handler on a background `threading.Thread`
  (Playwright's sync API can't share FastAPI's asyncio loop). `session.ask()`
  blocks that thread on a `threading.Event` until
  `POST /automation/{id}/answer` calls `provide_answer()`.
- All handlers launch Chromium with `headless=False` and pause for
  confirmation before any final submit click (`confirm_before_submit`).
- End-to-end smoke test: started a session against `https://example.com`
  (generic handler), confirmed it paused waiting for submit confirmation,
  answered it, and confirmed it completed with a saved screenshot served from
  `/screenshots/{session_id}.png`.
- Had to run `playwright install chromium` before the first automation test -
  the pip package alone doesn't ship browser binaries.

## Dashboard

- `application_streak_days` is computed by walking backward from "today"
  through the distinct dates in `Application.date_applied` until a gap is
  found.
- "New jobs since last visit" uses an in-memory `_last_viewed_at` timestamp
  (resets on backend restart) - acceptable for a single-user local app, noted
  as a roadmap item to persist if needed.

## Session 2 — 2026-06-12
- Replaced all web scraping with legitimate APIs (JSearch, RemoteOK, WWR RSS)
- Added Windows desktop shortcut with custom TF icon
- Added start/stop batch scripts
- Removed beautifulsoup4 and fake-useragent dependencies
- App now fully TOS-compliant for job searching
