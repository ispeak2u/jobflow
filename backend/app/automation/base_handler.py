"""Shared Playwright helpers for ATS auto-apply handlers.

RISK WARNING: Automating job applications on LinkedIn, Indeed, Workday,
Greenhouse, and Lever may violate each platform's Terms of Service and can
put your account at risk (rate limiting, CAPTCHAs, suspension). Every handler
in this package launches a VISIBLE (non-headless) browser so you can
supervise and intervene at any time, and pauses for confirmation before any
final submit click. Use at your own risk and only on sites where you are
comfortable automating form-filling.
"""
from __future__ import annotations

import re
from pathlib import Path

from playwright.sync_api import Page

from app.config import settings

FIELD_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"first\s*name", re.I), "first_name"),
    (re.compile(r"last\s*name", re.I), "last_name"),
    (re.compile(r"full\s*name|your\s*name|^name$", re.I), "name"),
    (re.compile(r"e-?mail", re.I), "email"),
    (re.compile(r"phone", re.I), "phone"),
    (re.compile(r"linkedin", re.I), "linkedin_url"),
    (re.compile(r"location|city", re.I), "location"),
    (re.compile(r"work\s*auth|sponsorship|visa|authorized", re.I), "work_auth"),
    (re.compile(r"salary|compensation|pay\s*expect", re.I), "salary_min"),
]


def launch_browser(playwright):
    """Always launch a VISIBLE browser so the user can supervise/intervene."""
    return playwright.chromium.launch(headless=False)


def describe_field(page: Page, field) -> str:
    for attr in ("aria-label", "placeholder", "name", "id"):
        try:
            value = field.get_attribute(attr)
        except Exception:
            value = None
        if value:
            return value
    field_id = None
    try:
        field_id = field.get_attribute("id")
    except Exception:
        pass
    if field_id:
        label = page.locator(f"label[for='{field_id}']")
        if label.count() > 0:
            try:
                return label.first.inner_text()
            except Exception:
                pass
    return ""


def field_is_required(field) -> bool:
    try:
        if field.get_attribute("required") is not None:
            return True
        if field.get_attribute("aria-required") == "true":
            return True
    except Exception:
        pass
    return False


def screening_answer_for(label_text: str, profile: dict) -> str | None:
    for sa in profile.get("screening_answers", []):
        pattern = sa.get("question_pattern", "")
        if pattern and re.search(pattern, label_text, re.I):
            return sa.get("answer")
    return None


def profile_value_for_label(label_text: str, profile: dict) -> str | None:
    answer = screening_answer_for(label_text, profile)
    if answer is not None:
        return answer
    for pattern, key in FIELD_PATTERNS:
        if pattern.search(label_text):
            value = profile.get(key)
            if value is None:
                return None
            return str(value)
    return None


def fill_text_inputs(page: Page, profile: dict, session) -> None:
    """Best-effort form fill: match visible text/email/tel/textarea inputs to
    profile fields or screening answers by label/placeholder/name. Any
    required field that can't be matched is sent to the user via
    `session.ask()` and the UI pauses until they answer.
    """
    inputs = page.locator("input[type=text], input[type=email], input[type=tel], input:not([type]), textarea")
    try:
        count = inputs.count()
    except Exception:
        return

    for i in range(count):
        field = inputs.nth(i)
        try:
            if not field.is_visible():
                continue
            if (field.input_value() or "").strip():
                continue
        except Exception:
            continue

        label_text = describe_field(page, field)
        value = profile_value_for_label(label_text, profile)
        if value:
            try:
                field.fill(value)
            except Exception:
                pass
        elif field_is_required(field):
            answer = session.ask(f"Please provide a value for: '{label_text or 'unlabeled field'}'")
            if answer:
                try:
                    field.fill(answer)
                except Exception:
                    pass


def upload_resume(page: Page, profile: dict) -> bool:
    resume_path = profile.get("resume_default_path")
    if not resume_path or not Path(resume_path).exists():
        return False
    file_inputs = page.locator("input[type=file]")
    if file_inputs.count() == 0:
        return False
    try:
        file_inputs.first.set_input_files(resume_path)
        return True
    except Exception:
        return False


def click_first_matching(page: Page, texts: list[str], role: str = "button", timeout: int = 4000) -> bool:
    for text in texts:
        locator = page.get_by_role(role, name=text, exact=False)
        if locator.count() > 0:
            try:
                if locator.first.is_visible():
                    locator.first.click(timeout=timeout)
                    return True
            except Exception:
                continue
    return False


def element_visible(page: Page, texts: list[str], role: str = "button") -> bool:
    for text in texts:
        locator = page.get_by_role(role, name=text, exact=False)
        if locator.count() > 0:
            try:
                if locator.first.is_visible():
                    return True
            except Exception:
                continue
    return False


def confirm_before_submit(session, page: Page, submit_texts: list[str]) -> bool:
    """Pause and let the user review the application before clicking a final
    submit button. Returns True if the user confirmed and the click
    succeeded.
    """
    answer = session.ask(
        "Review the application in the browser window. Reply 'submit' to let "
        "TalentFlow click the final submit button, or anything else to leave "
        "it for you to submit manually."
    )
    if answer.strip().lower() == "submit":
        return click_first_matching(page, submit_texts)
    return False


def take_screenshot(page: Page, session) -> str:
    path = settings.screenshots_dir / f"{session.session_id}.png"
    page.screenshot(path=str(path), full_page=True)
    return f"/screenshots/{path.name}"
