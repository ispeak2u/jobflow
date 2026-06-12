import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Resume, ScreeningAnswer, UserProfile
from app.schemas import (
    ResumeOut,
    ScreeningAnswerIn,
    ScreeningAnswerOut,
    UserProfileOut,
    UserProfileUpdate,
)

router = APIRouter(prefix="/profile", tags=["profile"])


def get_or_create_profile(db: Session) -> UserProfile:
    profile = db.query(UserProfile).first()
    if profile is None:
        profile = UserProfile(
            location="Remote",
            target_titles=[
                "Talent Acquisition Consultant",
                "Talent Acquisition Specialist",
                "Talent Acquisition Partner",
                "Sourcing Specialist",
                "Talent Acquisition Coordinator",
            ],
            excluded_companies=[],
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def _serialize(db: Session, profile: UserProfile) -> UserProfileOut:
    screening = db.query(ScreeningAnswer).all()
    resumes = db.query(Resume).all()
    return UserProfileOut(
        id=profile.id,
        name=profile.name,
        email=profile.email,
        phone=profile.phone,
        linkedin_url=profile.linkedin_url,
        location=profile.location,
        work_auth=profile.work_auth,
        salary_min=profile.salary_min,
        resume_default_path=profile.resume_default_path,
        target_titles=profile.target_titles or [],
        excluded_companies=profile.excluded_companies or [],
        screening_answers=[ScreeningAnswerOut.model_validate(s) for s in screening],
        resumes=[ResumeOut.model_validate(r) for r in resumes],
    )


@router.get("", response_model=UserProfileOut)
def get_profile(db: Session = Depends(get_db)):
    profile = get_or_create_profile(db)
    return _serialize(db, profile)


@router.put("", response_model=UserProfileOut)
def update_profile(payload: UserProfileUpdate, db: Session = Depends(get_db)):
    profile = get_or_create_profile(db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return _serialize(db, profile)


# ---------- Resumes ----------
@router.get("/resumes", response_model=list[ResumeOut])
def list_resumes(db: Session = Depends(get_db)):
    return db.query(Resume).all()


@router.post("/resumes", response_model=ResumeOut)
async def upload_resume(label: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    suffix = Path(file.filename or "resume.pdf").suffix
    stored_name = f"{uuid.uuid4().hex}{suffix}"
    dest = settings.resumes_dir / stored_name
    content = await file.read()
    dest.write_bytes(content)

    resume = Resume(
        label=label,
        filename=file.filename or stored_name,
        filepath=str(dest),
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


@router.delete("/resumes/{resume_id}")
def delete_resume(resume_id: int, db: Session = Depends(get_db)):
    resume = db.get(Resume, resume_id)
    if not resume:
        raise HTTPException(404, "Resume not found")
    path = Path(resume.filepath)
    if path.exists():
        path.unlink()
    db.delete(resume)
    db.commit()
    return {"ok": True}


# ---------- Screening answers ----------
@router.get("/screening-answers", response_model=list[ScreeningAnswerOut])
def list_screening_answers(db: Session = Depends(get_db)):
    return db.query(ScreeningAnswer).all()


@router.post("/screening-answers", response_model=ScreeningAnswerOut)
def create_screening_answer(payload: ScreeningAnswerIn, db: Session = Depends(get_db)):
    answer = ScreeningAnswer(**payload.model_dump())
    db.add(answer)
    db.commit()
    db.refresh(answer)
    return answer


@router.put("/screening-answers/{answer_id}", response_model=ScreeningAnswerOut)
def update_screening_answer(answer_id: int, payload: ScreeningAnswerIn, db: Session = Depends(get_db)):
    answer = db.get(ScreeningAnswer, answer_id)
    if not answer:
        raise HTTPException(404, "Screening answer not found")
    answer.question_pattern = payload.question_pattern
    answer.answer = payload.answer
    db.commit()
    db.refresh(answer)
    return answer


@router.delete("/screening-answers/{answer_id}")
def delete_screening_answer(answer_id: int, db: Session = Depends(get_db)):
    answer = db.get(ScreeningAnswer, answer_id)
    if not answer:
        raise HTTPException(404, "Screening answer not found")
    db.delete(answer)
    db.commit()
    return {"ok": True}
