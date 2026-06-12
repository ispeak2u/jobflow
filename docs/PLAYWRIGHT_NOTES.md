# Playwright Scraping & Automation Notes

TalentFlow uses Playwright for the auto-apply module, and `httpx` +
BeautifulSoup for job-board scraping. Several of the sites involved actively
prohibit automated access in their Terms of Service. This document summarizes
the risk per board/handler and how TalentFlow degrades gracefully.

## General approach

- **Visible browser.** Every automation handler launches Chromium with
  `headless=False` so you can watch and intervene at any time.
- **Pause on uncertainty.** Handlers call `session.ask(...)` for any required
  field they can't confidently map to your profile or screening answers, and
  always pause for confirmation before clicking a final "Submit" button.
- **Graceful scraper failures.** Each scraper returns `[]` on failure
  (network error, 4xx/5xx, unexpected markup) rather than raising, so one
  board going down never blocks the others. The orchestrator logs the error
  and continues.

## Reliable sources (public APIs/feeds - low risk)

| Board | Method | Notes |
|---|---|---|
| RemoteOK | Public JSON API (`remoteok.com/api`) | Stable, designed for programmatic use |
| We Work Remotely | RSS feeds | Stable, designed for programmatic use |
| Greenhouse | Public board API (`boards-api.greenhouse.io`) | Per-company opt-in job boards |
| Lever | Public postings API (`api.lever.co`) | Per-company opt-in job boards |
| Google Jobs | HTML search scrape with `site:` filters | Best-effort, may be rate-limited |

## Best-effort / higher-risk sources

These boards employ anti-bot detection (CAPTCHAs, fingerprinting, rate
limiting) and their Terms of Service generally prohibit scraping and/or
automated form submission. TalentFlow's implementations are best-effort:

- **LinkedIn** - scraping search results and automating Easy Apply both
  violate LinkedIn's ToS and risk account restriction/suspension. The
  `linkedin_handler` requires you to already be logged in (or log in when
  prompted) in the visible browser window.
- **Indeed** - similar risk profile to LinkedIn for both search scraping and
  Apply automation.
- **Glassdoor, ZipRecruiter, Wellfound, FlexJobs, Jobright.ai** - scraping may
  be blocked by anti-bot measures or paywalls (FlexJobs in particular gates
  most listings behind a subscription). Expect inconsistent results.
- **Workday** - application flows are long multi-page wizards that often
  require creating a candidate account per employer. `workday_handler` pauses
  immediately after clicking "Apply" so you can handle account creation/login
  yourself before it continues filling the form.

## Recommendations

- Treat LinkedIn/Indeed automation as something to run occasionally and
  supervise closely, not as a background batch job.
- If a board's scraper starts returning 0 results consistently, check
  whether the site's markup or anti-bot measures have changed - these
  scrapers are not guaranteed to remain functional.
- Resumes and screenshots are stored locally under `backend/resumes/` and
  `backend/screenshots/` and are gitignored.
