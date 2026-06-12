from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    company: Mapped[str] = mapped_column(String(255))
    location: Mapped[str] = mapped_column(String(255), default="")
    salary_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    salary_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    salary_raw: Mapped[str] = mapped_column(String(255), default="Not Listed")
    url: Mapped[str] = mapped_column(String(1024), unique=True, index=True)
    source_board: Mapped[str] = mapped_column(String(64))
    description: Mapped[str] = mapped_column(Text, default="")
    date_posted: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    date_scraped: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    status: Mapped[str] = mapped_column(String(32), default="new")  # new/saved/applied/skipped/not_interested/archived
    status_updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    remote_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)

    applications: Mapped[list["Application"]] = relationship(back_populates="job")


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"))
    date_applied: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    method: Mapped[str] = mapped_column(String(32), default="manual")  # playwright/manual/external_link
    salary_range_applied: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[str] = mapped_column(String(32), default="Applied")
    notes: Mapped[str] = mapped_column(Text, default="")
    screenshot_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    confirmation_text: Mapped[str] = mapped_column(Text, default="")

    job: Mapped["Job"] = relationship(back_populates="applications")


class UserProfile(Base):
    __tablename__ = "user_profile"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), default="")
    email: Mapped[str] = mapped_column(String(255), default="")
    phone: Mapped[str] = mapped_column(String(64), default="")
    linkedin_url: Mapped[str] = mapped_column(String(512), default="")
    location: Mapped[str] = mapped_column(String(255), default="Remote")
    work_auth: Mapped[str] = mapped_column(String(255), default="")
    salary_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    resume_default_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    target_titles: Mapped[list] = mapped_column(JSON, default=list)
    excluded_companies: Mapped[list] = mapped_column(JSON, default=list)


class ScreeningAnswer(Base):
    __tablename__ = "screening_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_pattern: Mapped[str] = mapped_column(String(512))
    answer: Mapped[str] = mapped_column(String(512))


class SearchCache(Base):
    __tablename__ = "search_cache"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    board: Mapped[str] = mapped_column(String(64), index=True)
    query: Mapped[str] = mapped_column(String(255), index=True)
    last_scraped: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    result_count: Mapped[int] = mapped_column(Integer, default=0)


class ExpandedTitle(Base):
    __tablename__ = "expanded_titles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    seed_title: Mapped[str] = mapped_column(String(255))
    expanded_title: Mapped[str] = mapped_column(String(255))
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    label: Mapped[str] = mapped_column(String(255))
    filename: Mapped[str] = mapped_column(String(255))
    filepath: Mapped[str] = mapped_column(String(512))
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
