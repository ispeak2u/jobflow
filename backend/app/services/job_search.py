"""Job search via legitimate, TOS-compliant APIs.

Sources:
- JSearch (RapidAPI) - aggregates LinkedIn/Indeed/Glassdoor/ZipRecruiter and
  more via a licensed API. Requires RAPIDAPI_KEY.
- RemoteOK - public JSON API (https://remoteok.com/api), filtered to
  recruiting/HR/talent/sourcing tags.
- We Work Remotely - public RSS feed for the "Remote HR" category.

Playwright is never used here - it is reserved for the auto-apply module
(see app/automation/).
"""

import asyncio
import hashlib
import re
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import feedparser
import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.models import ExpandedTitle, Job, SearchCache, UserProfile


@dataclass
class JobResult:
    title: str
    company: str
    location: str
    url: str
    source_board: str
    salary_min: float | None = None
    salary_max: float | None = None
    salary_raw: str = "Not Listed"
    description: str = ""
    date_posted: datetime | None = None
    remote_confirmed: bool = True


# ---------- Shared helpers ----------

REMOTE_HINTS = [
    "remote",
    "100% remote",
    "work from home",
    "wfh",
    "distributed",
    "anywhere",
    "worldwide",
    "fully remote",
]

NON_REMOTE_HINTS = [
    "hybrid",
    "on-site",
    "onsite",
    "on site",
    "in office",
    "in-office",
    "relocation required",
    "must relocate",
    "must be located in",
    "in-person",
]


def is_remote(*texts: str) -> bool:
    """Heuristic: confirm remote-only postings, filtering out hybrid/onsite/relocation."""
    combined = " ".join(t.lower() for t in texts if t)
    if any(hint in combined for hint in NON_REMOTE_HINTS):
        return False
    return any(hint in combined for hint in REMOTE_HINTS)


def title_matches(job_title: str, target_titles: list[str]) -> bool:
    job_title_l = job_title.lower()
    for target in target_titles:
        words = [w for w in re.split(r"\s+", target.lower()) if len(w) > 2]
        if not words:
            continue
        if all(w in job_title_l for w in words):
            return True
        if target.lower() in job_title_l:
            return True
    return False


def _format_salary(salary_min: float | None, salary_max: float | None) -> str:
    if salary_min is None and salary_max is None:
        return "Not Listed"
    if salary_min is not None and salary_max is not None and salary_min != salary_max:
        return f"${salary_min:,.0f} - ${salary_max:,.0f}"
    value = salary_min if salary_min is not None else salary_max
    return f"${value:,.0f}"


# ---------- JSearch (RapidAPI) ----------

JSEARCH_EMPLOYMENT_TYPES = "FULLTIME,CONTRACTOR,PARTTIME"
JSEARCH_JOB_REQUIREMENTS = "no_experience,under_3_years_experience,more_than_3_years_experience"
JSEARCH_NUM_PAGES = 3


def _jsearch_headers() -> dict:
    return {
        "X-RapidAPI-Key": settings.rapidapi_key,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
    }


async def _jsearch_search_title(client: httpx.AsyncClient, title: str) -> list[dict]:
    params = {
        "query": f"{title} remote",
        "employment_types": JSEARCH_EMPLOYMENT_TYPES,
        "job_requirements": JSEARCH_JOB_REQUIREMENTS,
        "remote_jobs_only": "true",
        "num_pages": str(JSEARCH_NUM_PAGES),
    }
    resp = await client.get(f"{settings.jsearch_base_url}/search", params=params)
    resp.raise_for_status()
    body = resp.json()
    return body.get("data") or []


async def search_jsearch(titles: list[str]) -> list[JobResult]:
    if not settings.rapidapi_key:
        raise RuntimeError("RAPIDAPI_KEY is not configured - skipping JSearch")

    results: list[JobResult] = []
    seen_ids: set[str] = set()

    async with httpx.AsyncClient(timeout=30, headers=_jsearch_headers()) as client:
        for i, title in enumerate(titles):
            try:
                jobs = await _jsearch_search_title(client, title)
            except httpx.HTTPError:
                continue

            for item in jobs:
                job_id = item.get("job_id")
                if not job_id or job_id in seen_ids:
                    continue
                seen_ids.add(job_id)

                url = item.get("job_apply_link") or item.get("job_google_link") or ""
                if not url:
                    continue

                location_parts = [
                    p for p in (item.get("job_city"), item.get("job_state"), item.get("job_country")) if p
                ]
                location = ", ".join(location_parts) if location_parts else "Remote"
                if item.get("job_is_remote"):
                    location = "Remote"

                salary_min = item.get("job_min_salary")
                salary_max = item.get("job_max_salary")

                date_posted: datetime | None = None
                posted_raw = item.get("job_posted_at_datetime_utc")
                if posted_raw:
                    try:
                        date_posted = datetime.fromisoformat(posted_raw.replace("Z", "+00:00"))
                    except ValueError:
                        date_posted = None

                results.append(
                    JobResult(
                        title=item.get("job_title", title),
                        company=item.get("employer_name", "Unknown"),
                        location=location,
                        url=url,
                        source_board="JSearch",
                        salary_min=salary_min,
                        salary_max=salary_max,
                        salary_raw=_format_salary(salary_min, salary_max),
                        description=item.get("job_description", ""),
                        date_posted=date_posted,
                        remote_confirmed=bool(item.get("job_is_remote", True)),
                    )
                )

            # be polite between per-title requests
            if i < len(titles) - 1:
                await asyncio.sleep(1)

    return results


async def fetch_job_details(job_id: str) -> dict | None:
    """Fetch the full job description for a JSearch job_id (used on-demand, not during bulk search)."""
    if not settings.rapidapi_key:
        return None
    async with httpx.AsyncClient(timeout=30, headers=_jsearch_headers()) as client:
        try:
            resp = await client.get(f"{settings.jsearch_base_url}/job-details", params={"job_id": job_id})
            resp.raise_for_status()
        except httpx.HTTPError:
            return None
    body = resp.json()
    data = body.get("data") or []
    return data[0] if data else None


# ---------- RemoteOK (public API) ----------

REMOTEOK_API_URL = "https://remoteok.com/api"
REMOTEOK_TA_TAGS = {"recruiting", "hr", "talent", "sourcing"}


async def search_remoteok(titles: list[str]) -> list[JobResult]:
    headers = {"User-Agent": "Mozilla/5.0 (TalentFlow job search tool)"}
    async with httpx.AsyncClient(timeout=20, headers=headers) as client:
        resp = await client.get(REMOTEOK_API_URL)
        resp.raise_for_status()
        data = resp.json()

    results: list[JobResult] = []
    for item in data:
        if not isinstance(item, dict) or "position" not in item:
            continue  # first element is feed metadata, skip it

        job_title = item.get("position", "")
        tags = [t.lower() for t in (item.get("tags") or [])]
        tag_match = any(tag in REMOTEOK_TA_TAGS for tag in tags)
        if not tag_match and not title_matches(job_title, titles):
            continue

        salary_min = item.get("salary_min")
        salary_max = item.get("salary_max")
        salary_raw = _format_salary(salary_min, salary_max)

        date_posted: datetime | None = None
        epoch = item.get("epoch")
        if epoch:
            date_posted = datetime.fromtimestamp(epoch, tz=timezone.utc)

        slug = item.get("slug") or item.get("id")
        url = item.get("url") or (f"https://remoteok.com/remote-jobs/{slug}" if slug else "")
        if not url:
            continue

        results.append(
            JobResult(
                title=job_title,
                company=item.get("company", "Unknown"),
                location=item.get("location") or "Remote",
                url=url,
                source_board="RemoteOK",
                salary_min=salary_min,
                salary_max=salary_max,
                salary_raw=salary_raw,
                description=item.get("description", ""),
                date_posted=date_posted,
                remote_confirmed=True,
            )
        )

    return results


# ---------- We Work Remotely (RSS) ----------

WWR_HR_FEED_URL = "https://weworkremotely.com/categories/remote-hr-jobs.rss"


async def search_weworkremotely(titles: list[str]) -> list[JobResult]:
    headers = {"User-Agent": "Mozilla/5.0 (TalentFlow job search tool)"}
    results: list[JobResult] = []

    async with httpx.AsyncClient(timeout=20, headers=headers) as client:
        resp = await client.get(WWR_HR_FEED_URL)
        resp.raise_for_status()
        feed = feedparser.parse(resp.text)

    for entry in feed.entries:
        raw_title = entry.get("title", "")
        if ":" in raw_title:
            company, job_title = raw_title.split(":", 1)
            company, job_title = company.strip(), job_title.strip()
        else:
            company, job_title = "Unknown", raw_title.strip()

        if not title_matches(job_title, titles):
            continue

        url = entry.get("link", "")
        if not url:
            continue

        date_posted: datetime | None = None
        if entry.get("published"):
            try:
                date_posted = parsedate_to_datetime(entry.published)
            except (TypeError, ValueError):
                date_posted = None

        results.append(
            JobResult(
                title=job_title,
                company=company,
                location="Remote",
                url=url,
                source_board="We Work Remotely",
                description=entry.get("summary", ""),
                date_posted=date_posted,
                remote_confirmed=True,
            )
        )

    return results


# ---------- Orchestrator ----------

SOURCES = [
    ("JSearch", search_jsearch),
    ("RemoteOK", search_remoteok),
    ("We Work Remotely", search_weworkremotely),
]


def _query_hash(titles: list[str]) -> str:
    joined = "|".join(sorted(t.lower() for t in titles))
    return hashlib.sha256(joined.encode()).hexdigest()


def get_search_titles(db: Session) -> list[str]:
    profile = db.query(UserProfile).first()
    target_titles = (profile.target_titles if profile else None) or []
    expanded = [row.expanded_title for row in db.query(ExpandedTitle).all()]
    seen: set[str] = set()
    titles: list[str] = []
    for t in [*target_titles, *expanded]:
        key = t.lower().strip()
        if key and key not in seen:
            seen.add(key)
            titles.append(t)
    return titles


def _upsert_job(db: Session, result: JobResult, excluded_companies: set[str]) -> bool:
    """Returns True if a new job row was inserted."""
    if result.company.lower() in excluded_companies:
        return False
    if not result.url:
        return False

    existing = db.query(Job).filter(Job.url == result.url).first()
    if existing:
        return False

    job = Job(
        title=result.title,
        company=result.company,
        location=result.location,
        salary_min=result.salary_min,
        salary_max=result.salary_max,
        salary_raw=result.salary_raw,
        url=result.url,
        source_board=result.source_board,
        description=result.description,
        date_posted=result.date_posted,
        remote_confirmed=result.remote_confirmed,
        status="new",
    )
    db.add(job)
    return True


async def run_search(db: Session, force_refresh: bool = False) -> AsyncGenerator[dict, None]:
    """Async generator yielding progress dicts: {board, status, count, error?, inserted?}."""
    titles = get_search_titles(db)
    if not titles:
        yield {"board": "all", "status": "error", "count": 0, "error": "No target job titles configured."}
        return

    profile = db.query(UserProfile).first()
    excluded_companies = {c.lower() for c in (profile.excluded_companies if profile else []) or []}

    qhash = _query_hash(titles)
    cache_cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.search_cache_hours)

    for board, search_fn in SOURCES:
        if not force_refresh:
            cached = (
                db.query(SearchCache)
                .filter(SearchCache.board == board, SearchCache.query == qhash)
                .first()
            )
            if cached and cached.last_scraped.replace(tzinfo=timezone.utc) > cache_cutoff:
                yield {"board": board, "status": "cached", "count": cached.result_count}
                continue

        yield {"board": board, "status": "running", "count": 0}

        try:
            job_results = await search_fn(titles)
        except Exception as exc:  # noqa: BLE001 - a source must degrade gracefully
            yield {"board": board, "status": "error", "count": 0, "error": str(exc)}
            continue

        inserted = 0
        for result in job_results:
            if _upsert_job(db, result, excluded_companies):
                inserted += 1
        db.commit()

        cache_row = (
            db.query(SearchCache).filter(SearchCache.board == board, SearchCache.query == qhash).first()
        )
        if cache_row is None:
            cache_row = SearchCache(board=board, query=qhash)
            db.add(cache_row)
        cache_row.last_scraped = datetime.now(timezone.utc)
        cache_row.result_count = len(job_results)
        db.commit()

        yield {"board": board, "status": "done", "count": len(job_results), "inserted": inserted}
