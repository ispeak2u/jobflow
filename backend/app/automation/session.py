import threading
from datetime import datetime, timezone


class AutomationSession:
    """Tracks the state of one Playwright auto-apply run.

    The Playwright run executes on a background thread (Playwright's sync API
    cannot run inside FastAPI's event loop). `ask()` blocks that thread until
    the frontend posts an answer via `provide_answer()`, which the automation
    router polls for via `/automation/{id}/status`.
    """

    def __init__(self, session_id: str, job_id: int, job_url: str, ats: str):
        self.session_id = session_id
        self.job_id = job_id
        self.job_url = job_url
        self.ats = ats
        self.status = "starting"  # starting | running | paused | completed | error
        self.pending_question: str | None = None
        self.confirmation_text: str = ""
        self.screenshot_path: str | None = None
        self.error_message: str | None = None
        self.created_at = datetime.now(timezone.utc)

        self._answer: str | None = None
        self._answer_event = threading.Event()

    def ask(self, question: str) -> str:
        self.pending_question = question
        self.status = "paused"
        self._answer_event.clear()
        self._answer_event.wait()
        self.status = "running"
        self.pending_question = None
        answer = self._answer or ""
        self._answer = None
        return answer

    def provide_answer(self, answer: str) -> None:
        self._answer = answer
        self._answer_event.set()

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "job_id": self.job_id,
            "ats": self.ats,
            "status": self.status,
            "pending_question": self.pending_question,
            "confirmation_text": self.confirmation_text,
            "screenshot_path": self.screenshot_path,
            "error_message": self.error_message,
        }


SESSIONS: dict[str, AutomationSession] = {}
