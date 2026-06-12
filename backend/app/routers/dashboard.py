from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application, Job, SearchCache
from app.schemas import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

# In-memory "last visited" marker for a single local user - resets on restart.
_last_viewed_at: datetime | None = None


def _compute_streak(db: Session, now: datetime) -> int:
    dates = {d.date() for (d,) in db.query(Application.date_applied).all() if d is not None}
    streak = 0
    day = now.date()
    while day in dates:
        streak += 1
        day -= timedelta(days=1)
    return streak


@router.get("/stats", response_model=DashboardStats)
def get_stats(db: Session = Depends(get_db)):
    global _last_viewed_at
    now = datetime.now(timezone.utc)

    last_cache = db.query(SearchCache).order_by(SearchCache.last_scraped.desc()).first()
    last_scrape_at = last_cache.last_scraped if last_cache else None

    jobs_last_scrape = 0
    if last_scrape_at:
        window_start = last_scrape_at - timedelta(minutes=10)
        jobs_last_scrape = db.query(Job).filter(Job.date_scraped >= window_start).count()

    since = _last_viewed_at or datetime(1970, 1, 1, tzinfo=timezone.utc)
    new_jobs_since_last_visit = (
        db.query(Job).filter(Job.status == "new", Job.date_scraped > since).count()
    )

    week_start = now - timedelta(days=7)
    month_start = now - timedelta(days=30)

    applications_this_week = db.query(Application).filter(Application.date_applied >= week_start).count()
    applications_this_month = db.query(Application).filter(Application.date_applied >= month_start).count()
    applications_all_time = db.query(Application).count()

    status_rows = db.query(Application.status, func.count(Application.id)).group_by(Application.status).all()
    status_breakdown = {status: count for status, count in status_rows}

    company_rows = (
        db.query(Job.company, func.count(Application.id).label("count"))
        .join(Application, Application.job_id == Job.id)
        .group_by(Job.company)
        .order_by(func.count(Application.id).desc())
        .limit(5)
        .all()
    )
    top_companies = [{"company": company, "count": count} for company, count in company_rows]

    application_streak_days = _compute_streak(db, now)

    _last_viewed_at = now

    return DashboardStats(
        jobs_last_scrape=jobs_last_scrape,
        last_scrape_at=last_scrape_at,
        new_jobs_since_last_visit=new_jobs_since_last_visit,
        applications_this_week=applications_this_week,
        applications_this_month=applications_this_month,
        applications_all_time=applications_all_time,
        status_breakdown=status_breakdown,
        top_companies=top_companies,
        application_streak_days=application_streak_days,
    )
