# Devlog

Notes from the initial build, in roughly chronological order.

## Session 5 — 2026-06-14

### Favicon & Browser Tab Icon
- Replaced the generic Vite favicon with a JobFlow-branded SVG: navy rounded square with
  "JF" in electric blue (#2D7DD2). Updated `frontend/public/favicon.svg`.
- Created `scripts/generate_assets.py` (uses Pillow) to produce all raster sizes from
  scratch with proper font centering and alpha-aware compositing:
  - `scripts/jobflow.ico` — multi-resolution ICO (256/128/64/32/16)
  - `frontend/public/favicon.ico` — browser ICO fallback
  - `frontend/public/favicon-16x16.png` — small PNG
  - `frontend/public/favicon-32x32.png` — standard PNG
  - `frontend/public/apple-touch-icon.png` — 180×180 solid-background PNG for iOS
- `frontend/index.html` now links all four favicon variants with correct `sizes=` and
  `type=` attributes; SVG is the primary (modern) hint, ICO is the fallback.

### Navbar Logo
- `Nav.tsx` now renders an inline SVG `JFLogoMark` (accent-blue rounded square +
  white "JF") as a clickable `<Link to="/">` on the left of every page.
- "JobFlow" wordmark hidden on small screens (`hidden sm:block`) so mobile shows only
  the icon.
- Added `end` prop to the Dashboard `NavLink` to prevent it staying active on all routes.

### Splash Screen
- New `SplashScreen.tsx` component: navy full-screen overlay, large JF mark in
  accent blue with white "JF", "JobFlow" wordmark, and "AI-powered job search" tagline.
- Content animates in with `splash-fade-in` keyframe (scale + opacity, 0.45 s).
- Auto-dismisses after 1.5 s with a 0.5 s CSS `transition-opacity` fade-out.
- `App.tsx` uses `sessionStorage` key `jobflow:splash_shown` so the splash only
  appears on the first tab load, not on React Router navigation between pages.

### Page Title Icons
- Created `JFBadge.tsx` — tiny reusable SVG component (navy rounded square + blue "JF")
  sized via a `size` prop (default 24 px).
- Added `<JFBadge size={26} />` to the `<h1>` on all five pages: Dashboard, Job Search,
  Saved Jobs, Applications, Settings.

## Session 4 — 2026-06-14

### Screening Questions Manager
- Replaced the plain `ScreeningAnswers` component with a full `ScreeningQuestionsManager`.
- Both question text and answer are now editable inline (previously question was read-only).
- Deleted items are removed immediately without resetting other unsaved edits.
- Added **Load Defaults** button (shown when list is empty) that seeds 10 pre-defined
  questions via the existing `/profile/screening-answers` POST endpoint; the salary
  question auto-fills from the user's `salary_min` setting.
- Added **Save All** button that batch-updates existing records (PUT) and creates new
  ones (POST) without triggering a full page reload between edits.
- Red 🗑️ trash-icon delete button per row.

### AI Title Expansion — User Selection Modal
- After Claude generates expanded titles, an inline panel shows all titles as checkboxes.
- All titles are checked by default; previously saved selections are restored from
  `localStorage` key `jobflow:title_selection`.
- **Select All** / **Deselect All** buttons; live counter shows
  "Searching with N of M suggested titles".
- **Search With Selected Titles** saves the selection to localStorage and pushes the
  chosen titles into `form.target_titles` (saved when the user clicks Save Settings).
- Panel collapses after use; "Show N expanded titles ▾" link re-opens it.

### Location Dropdown
- `Settings.tsx`: location field replaced by a `<select>` with five options:
  🌐 Remote Only · 🏢 Hybrid · 🏙️ Onsite · 🌐🏢 Remote + Hybrid · 🌐🏢🏙️ All Locations.
- `FilterBar.tsx`: new **Location** dropdown added as the first filter control;
  defaults to "Remote Only" matching the initial `JobSearch` filter state.
- `useJobs.ts`: added `location_type` to `JobFilters`. Client-side filtering is applied
  after the server response so no backend changes were needed. `buildQuery` excludes
  `location_type` from the URL to keep the API clean.
- `JobCard.tsx`: each card now shows a small coloured location badge (🌐 Remote /
  🏢 Hybrid / 🏙️ Onsite) derived from the job's raw location string.

### Work Authorization Dropdown
- `Settings.tsx`: `work_auth` text field replaced by a `<select>` with 10 visa/status
  options. The "H1-B Visa (Requires Sponsorship)" option value contains the literal
  string "Requires Sponsorship" so sponsorship detection requires no extra field.
- `JobCard.tsx`: a `userNeedsSponsorship` prop (boolean) is passed from `JobSearch`.
  When true and the job description/title/location contains "no sponsorship" language,
  a yellow ⚠️ No Sponsorship badge is shown on the card.
- `JobSearch.tsx`: loads `useProfile()` and computes
  `userNeedsSponsorship = profile?.work_auth?.includes('Requires Sponsorship')`.

### Cursor Hand Pointer
- Added a global CSS rule in `index.css` covering `button`, `select`, `[role="button"]`,
  `input[type="checkbox"]`, `input[type="radio"]`, `.clickable`, `.job-card-action`,
  and `a` with `cursor: pointer !important`.

### Search Performance
- `ProgressPanel.tsx`: added **Stop Search** button (red border, visible only while
  running) that closes the EventSource immediately and resets state.
- Added a linear progress bar that fills from 0 → 100 % as boards complete
  (`doneCount / boards.length`); shows a thin animated bar while the first
  board is still starting.
- Board badges are now green (done/cached) or red (error) for instant visual status.
- Added `onPartialUpdate` optional prop to `ProgressPanel`; it fires after each source
  completes (status `done` or `cached`) so the job list updates without waiting for all
  sources to finish.
- `useJobs.ts`: added `softReload` — fetches the latest jobs silently (no loading
  spinner) and is passed as `onPartialUpdate` in `JobSearch`, giving progressive results.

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
