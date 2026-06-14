# Changelog

All notable changes to this project are documented in this file.

## [1.4.0] - 2026-06-14
### Added
- JF favicon in browser tab across all browsers (SVG primary, ICO/PNG fallbacks,
  Apple Touch Icon)
- `scripts/generate_assets.py` — Pillow script to regenerate all icon sizes from scratch
- Navbar logo: accent-blue JF mark on every page, collapses to icon-only on mobile
- App loading splash screen: navy overlay, animated JF logo, auto-dismisses after
  1.5 s, only shown once per session
- Page title JF badge icon on Dashboard, Job Search, Saved Jobs, Applications, Settings

## [1.3.0] - 2026-06-14
### Added
- Screening Questions Manager: full inline edit of both question and answer, Load
  Defaults button (10 pre-seeded Q&A pairs), Save All batch-save, red 🗑️ delete button
- AI Title Expansion selection modal: checkbox list of all Claude-generated titles with
  Select All / Deselect All, live count display, persistent localStorage selection
- Location type dropdown on Settings and Job Search pages (Remote Only / Hybrid /
  Onsite / Remote + Hybrid / All Locations); defaults to Remote Only
- Client-side location filtering in `useJobs` via new `location_type` filter field
- Location badge on every job card (🌐 Remote / 🏢 Hybrid / 🏙️ Onsite)
- Work Authorization dropdown in Settings (10 visa/status options)
- ⚠️ No Sponsorship warning badge on job cards for users with sponsorship-requiring
  visa status when the job description indicates no sponsorship available
- Global `cursor: pointer` CSS rule covering all interactive elements
- Stop Search button in ProgressPanel to cancel an in-flight SSE search
- Linear progress bar in ProgressPanel showing per-source completion percentage
- `onPartialUpdate` callback in ProgressPanel fired after each source completes
- `softReload` in `useJobs` for background job-list refresh without a loading spinner
### Changed
- Job card board status badges now color-coded: green (done/cached), red (error)

## [1.2.0] - 2026-06-13
### Changed
- Renamed the app from TalentFlow to JobFlow throughout the codebase
  (frontend UI, API title, docs, scripts, and SQLite database file)
- Renamed `start_talentflow.bat` / `stop_talentflow.bat` to
  `start_jobflow.bat` / `stop_jobflow.bat`
- Regenerated the desktop icon with "JF" lettering (same navy color)

## [1.1.0] - 2026-06-12
### Changed
- Replaced Playwright scraping with JSearch RapidAPI integration
- Replaced BeautifulSoup scraping with RemoteOK public API
- Replaced Indeed/LinkedIn scraping with We Work Remotely RSS feed
- Playwright now used for auto-apply only — never for searching
### Added
- Windows desktop shortcut with custom TF navy icon
- start_talentflow.bat one-click launcher (later renamed to start_jobflow.bat)
- stop_talentflow.bat clean shutdown script (later renamed to stop_jobflow.bat)
### Removed
- beautifulsoup4 dependency
- fake-useragent dependency
- All direct LinkedIn/Indeed scraping code

## [0.1.0] - Initial build

### Added

- FastAPI backend with SQLite (Job, Application, UserProfile, ScreeningAnswer,
  SearchCache, ExpandedTitle, Resume models)
- User profile, resume upload, and screening Q&A management
- Claude-powered (streamed) seed-title expansion
- Scraper base classes, remote-only filtering, and title-matching heuristics
- Scrape orchestrator with 4-hour per-board caching and SSE progress events
- Reliable scrapers for RemoteOK, We Work Remotely, Greenhouse, Lever, and
  Google Jobs
- Best-effort scrapers for LinkedIn, Indeed, ZipRecruiter, Glassdoor,
  Wellfound, FlexJobs, and Jobright.ai
- Job Search page: result cards, filters (board, date, salary, search), sort,
  Apply via Playwright / Open Link / Save for Later / Skip actions
- Saved Jobs page with "Remove Selected" and "Archive All Older Than 7 Days"
  bulk actions
- Application tracker with status pipeline, inline notes, and CSV export
  (header-only export for zero rows)
- Playwright auto-apply module: ATS detection, visible-browser handlers for
  LinkedIn Easy Apply, Indeed Apply, Greenhouse, Lever, and Workday, plus a
  generic fallback; pause-for-input side panel
- Dashboard: scrape recency, application velocity, status breakdown donut
  chart, top companies, application streak
- Project docs (README, ARCHITECTURE, PLAYWRIGHT_NOTES, ROADMAP, DEVLOG) and
  GitHub Actions CI workflow
