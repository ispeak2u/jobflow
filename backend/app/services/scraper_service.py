import asyncio
import hashlib
import random
from collections.abc import AsyncGenerator
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.config import settings
from app.models import ExpandedTitle, Job, SearchCache, UserProfile
from app.scrapers.base import BaseScraper, ScrapedJob
from app.scrapers.flexjobs import FlexJobsScraper
from app.scrapers.glassdoor import GlassdoorScraper
from app.scrapers.google_jobs import GoogleJobsScraper
from app.scrapers.greenhouse import GreenhouseScraper
from app.scrapers.indeed import IndeedScraper
from app.scrapers.jobright import JobrightScraper
from app.scrapers.lever import LeverScraper
from app.scrapers.linkedin import LinkedInScraper
from app.scrapers.remoteok import RemoteOKScraper
from app.scrapers.weworkremotely import WeWorkRemotelyScraper
from app.scrapers.wellfound import WellfoundScraper
from app.scrapers.ziprecruiter import ZipRecruiterScraper

SCRAPERS: list[BaseScraper] = [
    RemoteOKScraper(),
    WeWorkRemotelyScraper(),
    GreenhouseScraper(),
    LeverScraper(),
    GoogleJobsScraper(),
    LinkedInScraper(),
    IndeedScraper(),
    ZipRecruiterScraper(),
    GlassdoorScraper(),
    WellfoundScraper(),
    FlexJobsScraper(),
    JobrightScraper(),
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


def _upsert_job(db: Session, scraped: ScrapedJob, excluded_companies: set[str]) -> bool:
    """Returns True if a new job row was inserted."""
    if scraped.company.lower() in excluded_companies:
        return False
    if not scraped.url:
        return False

    existing = db.query(Job).filter(Job.url == scraped.url).first()
    if existing:
        return False

    job = Job(
        title=scraped.title,
        company=scraped.company,
        location=scraped.location,
        salary_min=scraped.salary_min,
        salary_max=scraped.salary_max,
        salary_raw=scraped.salary_raw,
        url=scraped.url,
        source_board=scraped.source_board,
        description=scraped.description,
        date_posted=scraped.date_posted,
        remote_confirmed=scraped.remote_confirmed,
        status="new",
    )
    db.add(job)
    return True


async def run_search(db: Session, force_refresh: bool = False) -> AsyncGenerator[dict, None]:
    """Async generator yielding progress dicts: {board, status, count, error?}."""
    titles = get_search_titles(db)
    if not titles:
        yield {"board": "all", "status": "error", "count": 0, "error": "No target job titles configured."}
        return

    profile = db.query(UserProfile).first()
    excluded_companies = {c.lower() for c in (profile.excluded_companies if profile else []) or []}

    qhash = _query_hash(titles)
    cache_cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.search_cache_hours)

    for i, scraper in enumerate(SCRAPERS):
        board = scraper.board_name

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
            scraped_jobs = await scraper.search(titles)
        except Exception as exc:  # noqa: BLE001 - scraping must degrade gracefully
            yield {"board": board, "status": "error", "count": 0, "error": str(exc)}
            scraped_jobs = []
        else:
            inserted = 0
            for scraped in scraped_jobs:
                if _upsert_job(db, scraped, excluded_companies):
                    inserted += 1
            db.commit()

            cache_row = (
                db.query(SearchCache)
                .filter(SearchCache.board == board, SearchCache.query == qhash)
                .first()
            )
            if cache_row is None:
                cache_row = SearchCache(board=board, query=qhash)
                db.add(cache_row)
            cache_row.last_scraped = datetime.now(timezone.utc)
            cache_row.result_count = len(scraped_jobs)
            db.commit()

            yield {"board": board, "status": "done", "count": len(scraped_jobs), "inserted": inserted}

        # polite random delay between boards (skip after the last one)
        if i < len(SCRAPERS) - 1:
            await asyncio.sleep(random.uniform(2, 5))
