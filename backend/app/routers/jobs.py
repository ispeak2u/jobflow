from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application, Job, utcnow
from app.schemas import (
    ApplicationOut,
    ArchiveOldRequest,
    BulkStatusUpdate,
    JobOut,
    JobStatusUpdate,
    MarkAppliedRequest,
)
from app.routers.profile import get_or_create_profile

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobOut])
def list_jobs(
    status: str | None = Query(default="new"),
    source_board: str | None = None,
    date_posted: str | None = None,  # today | week | month
    min_salary: float | None = None,
    max_salary: float | None = None,
    search: str | None = None,
    sort: str = "recent",  # recent | relevance | company
    db: Session = Depends(get_db),
):
    query = db.query(Job)

    if status:
        query = query.filter(Job.status == status)
    if source_board:
        query = query.filter(Job.source_board == source_board)

    if date_posted:
        now = datetime.now(timezone.utc)
        cutoffs = {"today": timedelta(days=1), "week": timedelta(days=7), "month": timedelta(days=30)}
        cutoff = cutoffs.get(date_posted)
        if cutoff:
            since = now - cutoff
            query = query.filter(or_(Job.date_posted >= since, Job.date_posted.is_(None) & (Job.date_scraped >= since)))

    if min_salary is not None:
        query = query.filter(or_(Job.salary_max >= min_salary, Job.salary_max.is_(None)))
    if max_salary is not None:
        query = query.filter(or_(Job.salary_min <= max_salary, Job.salary_min.is_(None)))

    if search:
        like = f"%{search}%"
        query = query.filter(
            or_(Job.title.ilike(like), Job.company.ilike(like), Job.description.ilike(like))
        )

    if sort == "company":
        query = query.order_by(Job.company.asc())
    elif sort == "relevance":
        profile = get_or_create_profile(db)
        target_titles = [t.lower() for t in (profile.target_titles or [])]
        jobs = query.all()

        def relevance_key(job: Job):
            title_l = job.title.lower()
            exact = any(t == title_l for t in target_titles)
            contains = any(t in title_l for t in target_titles)
            return (not exact, not contains, -(job.date_posted or job.date_scraped).timestamp())

        return sorted(jobs, key=relevance_key)
    else:  # recent
        query = query.order_by(Job.date_posted.desc().nullslast(), Job.date_scraped.desc())

    return query.all()


@router.patch("/{job_id}/status", response_model=JobOut)
def update_job_status(job_id: int, payload: JobStatusUpdate, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    job.status = payload.status
    job.status_updated_at = utcnow()
    db.commit()
    db.refresh(job)
    return job


@router.post("/bulk-status")
def bulk_update_status(payload: BulkStatusUpdate, db: Session = Depends(get_db)):
    updated = (
        db.query(Job)
        .filter(Job.id.in_(payload.job_ids))
        .update({"status": payload.status, "status_updated_at": utcnow()}, synchronize_session=False)
    )
    db.commit()
    return {"updated": updated}


@router.post("/archive-old")
def archive_old(payload: ArchiveOldRequest, db: Session = Depends(get_db)):
    cutoff = utcnow() - timedelta(days=payload.older_than_days)
    updated = (
        db.query(Job)
        .filter(Job.status == payload.status, Job.status_updated_at < cutoff)
        .update({"status": "archived", "status_updated_at": utcnow()}, synchronize_session=False)
    )
    db.commit()
    return {"updated": updated}


@router.post("/{job_id}/mark-applied", response_model=ApplicationOut)
def mark_applied(job_id: int, payload: MarkAppliedRequest, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    job.status = "applied"
    job.status_updated_at = utcnow()
    application = Application(
        job_id=job.id,
        method=payload.method,
        salary_range_applied=payload.salary_range_applied or job.salary_raw,
        status="Applied",
        notes=payload.notes,
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("/sources", response_model=list[str])
def list_source_boards(db: Session = Depends(get_db)):
    rows = db.query(Job.source_board).distinct().all()
    return sorted({row[0] for row in rows})
