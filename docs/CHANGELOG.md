# Changelog

All notable changes to this project are documented in this file.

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
