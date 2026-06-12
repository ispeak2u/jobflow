"""Workday application form handler.

RISK WARNING: see base_handler module docstring. Workday application flows
are typically long multi-page wizards that often require creating a
candidate account first. This handler is intentionally conservative: it asks
the user to handle account creation/login, then fills what it can on each
page of the wizard, pausing for anything it can't confidently fill and for
confirmation before any final submit click.
"""
from playwright.sync_api import sync_playwright

from app.automation import base_handler

APPLY_TEXTS = ["Apply", "Apply Manually", "Apply Now"]
NEXT_TEXTS = ["Next", "Save and Continue", "Continue"]
SUBMIT_TEXTS = ["Submit", "Submit Application"]
MAX_STEPS = 12


def run(session, profile: dict) -> None:
    with sync_playwright() as pw:
        browser = base_handler.launch_browser(pw)
        page = browser.new_page()
        try:
            page.goto(session.job_url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(1500)

            base_handler.click_first_matching(page, APPLY_TEXTS)
            page.wait_for_timeout(1000)

            session.ask(
                "Workday often requires a candidate account. If this posting now shows a "
                "sign-in/account-creation screen, handle that in the browser window, then "
                "reply 'continue' once you're on the application form."
            )

            for _ in range(MAX_STEPS):
                base_handler.upload_resume(page, profile)
                base_handler.fill_text_inputs(page, profile, session)

                if base_handler.element_visible(page, SUBMIT_TEXTS):
                    break
                if not base_handler.click_first_matching(page, NEXT_TEXTS):
                    break
                page.wait_for_timeout(1500)

            base_handler.confirm_before_submit(session, page, SUBMIT_TEXTS)
            session.confirmation_text = "Workday application flow completed - review the screenshot before relying on it."
            session.screenshot_path = base_handler.take_screenshot(page, session)
        finally:
            browser.close()
