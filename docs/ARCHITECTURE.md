# Architecture

## Overview

TalentFlow is a local-only, single-user app: a FastAPI backend backed by SQLite,
and a React + TypeScript + Tailwind frontend. There is no authentication and no
multi-tenancy - all data belongs to one user.

```
/TalentFlow
  /backend
    app/
      main.py            FastAPI app, CORS, static mounts, router registration
      config.py           Settings (pydantic-settings, loads backend/.env)
      database.py          SQLAlchemy engine/session, Base, init_db()
      models.py            SQLAlchemy models (Job, Application, UserProfile, ...)
      schemas.py            Pydantic request/response models
      routers/
        jobs.py             list/filter jobs, status updates, bulk actions
        applications.py     list/update applications, CSV export
        profile.py          profile, resumes, screening Q&A
        search.py            scrape trigger (SSE), title expansion (SSE)
        dashboard.py          aggregate stats for the Dashboard page
        automation.py         Playwright auto-apply session start/poll/answer
      services/
        claude_service.py    Claude streaming title expansion
        scraper_service.py    scrape orchestrator (cache, dedupe, SSE progress)
        csv_service.py        application CSV export
      scrapers/
        base.py              shared dataclasses/helpers (ScrapedJob, remote
                              filter, title matching, salary parsing)
        remoteok.py, weworkremotely.py, greenhouse.py, lever.py,
        google_jobs.py        reliable scrapers (public APIs/feeds)
        linkedin.py, indeed.py, ziprecruiter.py, glassdoor.py,
        wellfound.py, flexjobs.py, jobright.py
                             best-effort scrapers, degrade gracefully
      automation/
        session.py           AutomationSession state + pause/resume
        detect.py             ATS detection from job URL
        base_handler.py       shared Playwright helpers (fill, upload, screenshot)
        linkedin_handler.py, indeed_handler.py, greenhouse_handler.py,
        lever_handler.py, workday_handler.py, generic_handler.py
  /frontend
    src/
      api/client.ts          typed fetch wrapper + shared TS types
      hooks/                  useJobs, useApplications, useProfile, useDashboard
      pages/                  Dashboard, JobSearch, SavedJobs, Applications, Settings
      components/             JobCard, FilterBar, ProgressPanel, SidePanel, Nav
```

## Data flow

### Scraping

1. The frontend calls `GET /search/run` (SSE). The backend builds the search
   title list (profile `target_titles` + Claude-expanded titles).
2. For each board, the orchestrator checks `search_cache` - if the board was
   scraped within `SEARCH_CACHE_HOURS`, it's skipped (unless `force_refresh`).
3. Otherwise the board's scraper runs, results are filtered for remote-only
   and title relevance, deduped by `url`, and inserted as `Job` rows with
   `status="new"`.
4. A `{board, status, count}` event is streamed after each board; the
   orchestrator waits a random 2-5s between boards.

### Title expansion

`GET /search/expand-titles/stream` streams a Claude completion that expands
the profile's seed titles into a broader list, persisted to `expanded_titles`.

### Job triage -> Applications

Updating a job's status to `applied` (via "Mark as Applied") creates an
`Application` row linked to the `Job`. The Applications page lets you progress
that row through the pipeline (`Applied -> Phone Screen -> Interview -> Offer /
Rejected / Withdrew`) and export the table to CSV.

### Auto-apply

`POST /automation/start` detects the ATS from the job URL, spawns a background
thread running the matching handler (Playwright, **visible** browser), and
returns a `session_id`. The handler fills what it can from the user profile
and screening answers; anything it can't confidently fill calls
`session.ask(...)`, which blocks the thread and surfaces a `pending_question`
via `GET /automation/{id}/status`. The frontend's `SidePanel` polls every 1.5s
and posts the user's reply to `POST /automation/{id}/answer` to resume.

### Dashboard

`GET /dashboard/stats` aggregates scrape recency, application counts (week/
month/all-time), a status breakdown for the donut chart, top companies, and
an application streak computed from `Application.date_applied`.

## SQLite schema

See `backend/app/models.py` for the authoritative definitions. Tables:
`jobs`, `applications`, `user_profile`, `screening_answers`, `search_cache`,
`expanded_titles`, `resumes`.

## Key implementation notes

- SSE endpoints create their own `SessionLocal()` rather than using FastAPI's
  `Depends(get_db)`, because the dependency-injected session is closed before
  a `StreamingResponse` generator finishes.
- The Playwright sync API cannot run inside FastAPI's asyncio event loop, so
  automation handlers run on a dedicated background thread per session.
