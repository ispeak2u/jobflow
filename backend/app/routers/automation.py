import threading
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.automation import generic_handler, greenhouse_handler, indeed_handler, lever_handler, linkedin_handler, workday_handler
from app.automation.detect import detect_ats
from app.automation.session import SESSIONS, AutomationSession
from app.database import get_db
from app.models import Job, ScreeningAnswer
from app.routers.profile import get_or_create_profile
from app.schemas import AutomationAnswerRequest, AutomationStartRequest

router = APIRouter(prefix="/automation", tags=["automation"])

HANDLERS = {
    "linkedin": linkedin_handler.run,
    "indeed": indeed_handler.run,
    "greenhouse": greenhouse_handler.run,
    "workday": workday_handler.run,
    "lever": lever_handler.run,
    "generic": generic_handler.run,
}


def _build_profile_dict(db: Session) -> dict:
    profile = get_or_create_profile(db)
    return {
        "name": profile.name,
        "email": profile.email,
        "phone": profile.phone,
        "linkedin_url": profile.linkedin_url,
        "location": profile.location,
        "work_auth": profile.work_auth,
        "salary_min": profile.salary_min,
        "resume_default_path": profile.resume_default_path,
        "screening_answers": [
            {"question_pattern": s.question_pattern, "answer": s.answer}
            for s in db.query(ScreeningAnswer).all()
        ],
    }


def _run_session(session: AutomationSession, handler, profile_data: dict) -> None:
    try:
        session.status = "running"
        handler(session, profile_data)
        session.status = "completed"
    except Exception as e:  # noqa: BLE001 - surface any automation failure to the UI
        session.status = "error"
        session.error_message = str(e)


@router.post("/start")
def start_automation(payload: AutomationStartRequest, db: Session = Depends(get_db)):
    job = db.get(Job, payload.job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    profile_data = _build_profile_dict(db)

    session_id = uuid.uuid4().hex
    ats = detect_ats(job.url)
    session = AutomationSession(session_id=session_id, job_id=job.id, job_url=job.url, ats=ats)
    SESSIONS[session_id] = session

    handler = HANDLERS.get(ats, generic_handler.run)
    thread = threading.Thread(target=_run_session, args=(session, handler, profile_data), daemon=True)
    thread.start()

    return session.to_dict()


@router.get("/{session_id}/status")
def get_status(session_id: str):
    session = SESSIONS.get(session_id)
    if not session:
        raise HTTPException(404, "Automation session not found")
    return session.to_dict()


@router.post("/{session_id}/answer")
def answer_question(session_id: str, payload: AutomationAnswerRequest):
    session = SESSIONS.get(session_id)
    if not session:
        raise HTTPException(404, "Automation session not found")
    if session.status != "paused":
        raise HTTPException(409, "Automation session is not waiting for an answer")
    session.provide_answer(payload.answer)
    return session.to_dict()
