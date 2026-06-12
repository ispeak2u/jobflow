from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Application
from app.schemas import ApplicationOut, ApplicationUpdate
from app.services.csv_service import applications_to_csv

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("", response_model=list[ApplicationOut])
def list_applications(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Application).options(joinedload(Application.job))
    if status:
        query = query.filter(Application.status == status)
    return query.order_by(Application.date_applied.desc()).all()


@router.patch("/{application_id}", response_model=ApplicationOut)
def update_application(application_id: int, payload: ApplicationUpdate, db: Session = Depends(get_db)):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(404, "Application not found")

    if payload.status is not None:
        application.status = payload.status
    if payload.notes is not None:
        application.notes = payload.notes
    if payload.salary_range_applied is not None:
        application.salary_range_applied = payload.salary_range_applied

    db.commit()
    db.refresh(application)
    return application


@router.get("/export")
def export_applications(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Application).options(joinedload(Application.job))
    if status:
        query = query.filter(Application.status == status)
    applications = query.order_by(Application.date_applied.desc()).all()

    csv_content = applications_to_csv(applications)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    filename = f"talentflow_applications_{today}.csv"
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
