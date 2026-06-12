from datetime import datetime

from pydantic import BaseModel, ConfigDict


# ---------- Jobs ----------
class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    company: str
    location: str
    salary_min: float | None
    salary_max: float | None
    salary_raw: str
    url: str
    source_board: str
    description: str
    date_posted: datetime | None
    date_scraped: datetime
    status: str
    status_updated_at: datetime
    remote_confirmed: bool


class JobStatusUpdate(BaseModel):
    status: str


class BulkStatusUpdate(BaseModel):
    job_ids: list[int]
    status: str


class ArchiveOldRequest(BaseModel):
    status: str = "saved"
    older_than_days: int = 7


class MarkAppliedRequest(BaseModel):
    salary_range_applied: str = ""
    notes: str = ""
    method: str = "manual"  # manual | external_link | playwright


# ---------- Applications ----------
class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    date_applied: datetime
    method: str
    salary_range_applied: str
    status: str
    notes: str
    screenshot_path: str | None
    confirmation_text: str
    job: JobOut


class ApplicationUpdate(BaseModel):
    status: str | None = None
    notes: str | None = None
    salary_range_applied: str | None = None


# ---------- User profile ----------
class ScreeningAnswerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    question_pattern: str
    answer: str


class ScreeningAnswerIn(BaseModel):
    question_pattern: str
    answer: str


class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str
    filename: str
    filepath: str
    uploaded_at: datetime


class UserProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    phone: str
    linkedin_url: str
    location: str
    work_auth: str
    salary_min: float | None
    resume_default_path: str | None
    target_titles: list[str]
    excluded_companies: list[str]
    screening_answers: list[ScreeningAnswerOut] = []
    resumes: list[ResumeOut] = []


class UserProfileUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    linkedin_url: str | None = None
    location: str | None = None
    work_auth: str | None = None
    salary_min: float | None = None
    resume_default_path: str | None = None
    target_titles: list[str] | None = None
    excluded_companies: list[str] | None = None


# ---------- Search / title expansion ----------
class ExpandedTitleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    seed_title: str
    expanded_title: str
    generated_at: datetime


class SearchRunRequest(BaseModel):
    force_refresh: bool = False


# ---------- Automation ----------
class AutomationStartRequest(BaseModel):
    job_id: int


class AutomationAnswerRequest(BaseModel):
    answer: str


# ---------- Dashboard ----------
class DashboardStats(BaseModel):
    jobs_last_scrape: int
    last_scrape_at: datetime | None
    new_jobs_since_last_visit: int
    applications_this_week: int
    applications_this_month: int
    applications_all_time: int
    status_breakdown: dict[str, int]
    top_companies: list[dict]
    application_streak_days: int
