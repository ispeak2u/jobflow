# Roadmap

## Done

- Project scaffold, SQLite schema, FastAPI app skeleton
- User profile, resumes, screening Q&A (Settings page)
- Claude-powered title expansion (streamed)
- Job search orchestrator with caching and SSE progress
- Job search via JSearch (RapidAPI), RemoteOK, and We Work Remotely RSS
- Job Search results page (cards, filters, sort, search)
- Saved Jobs queue with bulk actions
- Application tracker with CSV export
- Playwright auto-apply module (LinkedIn, Indeed, Greenhouse, Lever, Workday,
  generic handlers) with pause-for-input side panel
- Dashboard with stats and status breakdown donut chart
- Windows desktop shortcut with start/stop batch scripts

## Ideas for later

- Persist "last dashboard visit" across restarts (currently in-memory)
- Per-source search scheduling / background cron
- Resume tailoring suggestions via Claude
- Use JSearch `/job-details` to backfill full descriptions on demand
- Export application history to formats beyond CSV (e.g. JSON)
- Dark mode
