# Roadmap

## Done

- Project scaffold, SQLite schema, FastAPI app skeleton
- User profile, resumes, screening Q&A (Settings page)
- Claude-powered title expansion (streamed)
- Scraper orchestrator with caching and SSE progress
- Reliable scrapers: RemoteOK, We Work Remotely, Greenhouse, Lever, Google Jobs
- Best-effort scrapers: LinkedIn, Indeed, ZipRecruiter, Glassdoor, Wellfound,
  FlexJobs, Jobright.ai
- Job Search results page (cards, filters, sort, search)
- Saved Jobs queue with bulk actions
- Application tracker with CSV export
- Playwright auto-apply module (LinkedIn, Indeed, Greenhouse, Lever, Workday,
  generic handlers) with pause-for-input side panel
- Dashboard with stats and status breakdown donut chart

## Ideas for later

- Persist "last dashboard visit" across restarts (currently in-memory)
- Per-board scrape scheduling / background cron
- Resume tailoring suggestions via Claude
- Retry/backoff tuning for best-effort scrapers
- Export application history to formats beyond CSV (e.g. JSON)
- Dark mode
