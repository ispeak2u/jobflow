"""Lever application form handler.

RISK WARNING: see base_handler module docstring. Lever postings embed an
"Apply for this job" form near the bottom of the posting page with fields
like Full Name, Email, Phone, Resume/CV, and optional custom questions. This
handler scrolls to the form, fills what it can, and pauses for confirmation
before the final submit click.
"""
from playwright.sync_api import sync_playwright

from app.automation import base_handler

APPLY_TEXTS = ["Apply for this job"]
SUBMIT_TEXTS = ["Submit application", "Submit Application"]


def run(session, profile: dict) -> None:
    with sync_playwright() as pw:
        browser = base_handler.launch_browser(pw)
        page = browser.new_page()
        try:
            page.goto(session.job_url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(1000)

            base_handler.click_first_matching(page, APPLY_TEXTS, role="link")
            page.wait_for_timeout(1000)

            base_handler.upload_resume(page, profile)
            base_handler.fill_text_inputs(page, profile, session)

            base_handler.confirm_before_submit(session, page, SUBMIT_TEXTS)
            session.confirmation_text = "Lever application form filled - review the screenshot before relying on it."
            session.screenshot_path = base_handler.take_screenshot(page, session)
        finally:
            browser.close()
