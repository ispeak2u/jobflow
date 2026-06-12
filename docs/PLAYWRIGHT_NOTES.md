# Playwright Automation & Job Search Notes

TalentFlow searches for jobs exclusively via legitimate APIs/feeds (JSearch,
RemoteOK, We Work Remotely) - see `app/services/job_search.py`. Playwright is
reserved for the auto-apply module and is never used for searching. This
document summarizes the risk per apply handler and how TalentFlow degrades
gracefully.

## Job search sources (APIs/feeds - low risk)

| Source | Method | Notes |
|---|---|---|
| JSearch | RapidAPI (`jsearch.p.rapidapi.com/search`) | Licensed aggregator covering LinkedIn, Indeed, Glassdoor, ZipRecruiter, and more. Requires `RAPIDAPI_KEY`. |
| RemoteOK | Public JSON API (`remoteok.com/api`) | Stable, designed for programmatic use; filtered to recruiting/HR/talent/sourcing tags. |
| We Work Remotely | RSS feed (`remote-hr-jobs.rss`) | Stable, designed for programmatic use. |

Greenhouse (`boards-api.greenhouse.io`) and Lever (`api.lever.co`) public APIs
are used only when applying to a posting on those platforms - not for search.

## General approach (auto-apply)

- **Visible browser.** Every automation handler launches Chromium with
  `headless=False` so you can watch and intervene at any time.
- **Pause on uncertainty.** Handlers call `session.ask(...)` for any required
  field they can't confidently map to your profile or screening answers, and
  always pause for confirmation before clicking a final "Submit" button.

## Auto-apply handlers

- **LinkedIn Easy Apply** - automating Easy Apply may violate LinkedIn's ToS
  and risk account restriction/suspension. The `linkedin_handler` requires you
  to already be logged in (or log in when prompted) in the visible browser
  window.
- **Indeed Apply** - similar risk profile to LinkedIn for Apply automation.
- **Greenhouse / Lever** - apply directly against the company's hosted
  application form.
- **Workday** - application flows are long multi-page wizards that often
  require creating a candidate account per employer. `workday_handler` pauses
  immediately after clicking "Apply" so you can handle account creation/login
  yourself before it continues filling the form.
- **Generic fallback** - heuristic field-matching for forms that don't match a
  known ATS.

## Recommendations

- Treat LinkedIn/Indeed automation as something to run occasionally and
  supervise closely, not as a background batch job.
- Resumes and screenshots are stored locally under `backend/resumes/` and
  `backend/screenshots/` and are gitignored.
