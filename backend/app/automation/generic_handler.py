"""Generic fallback ATS handler.

RISK WARNING: opens the job posting URL in a visible browser and attempts a
best-effort form fill using heuristic label matching. Pauses and asks the
user for any required field it cannot confidently fill, and always pauses
for confirmation before clicking a final submit button. Many ATS
implementations differ significantly; this handler may not find an
"Apply"/submit button on every site.
"""
from playwright.sync_api import sync_playwright

from app.automation import base_handler

APPLY_TEXTS = ["Apply", "Apply Now", "Apply for this job", "Apply for this Job"]
SUBMIT_TEXTS = ["Submit Application", "Submit application", "Submit", "Send Application"]


def run(session, profile: dict) -> None:
    with sync_playwright() as pw:
        browser = base_handler.launch_browser(pw)
        page = browser.new_page()
        try:
            page.goto(session.job_url, wait_until="domcontentloaded", timeout=60000)

            base_handler.click_first_matching(page, APPLY_TEXTS)
            page.wait_for_timeout(1500)

            base_handler.upload_resume(page, profile)
            base_handler.fill_text_inputs(page, profile, session)

            base_handler.confirm_before_submit(session, page, SUBMIT_TEXTS)
            session.confirmation_text = "Generic handler completed - review the screenshot for the final page state."
            session.screenshot_path = base_handler.take_screenshot(page, session)
        finally:
            browser.close()
