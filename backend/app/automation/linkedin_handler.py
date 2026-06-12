"""LinkedIn Easy Apply handler.

RISK WARNING: Automating LinkedIn applications violates LinkedIn's Terms of
Service and may put your account at risk (rate limiting, CAPTCHAs,
suspension). This handler opens a VISIBLE browser; you must already be
logged into LinkedIn in that browser profile (or log in when prompted). It
steps through the multi-page "Easy Apply" modal, filling what it can on each
page, and pauses for confirmation before the final submit click.
"""
from playwright.sync_api import sync_playwright

from app.automation import base_handler

EASY_APPLY_TEXTS = ["Easy Apply"]
NEXT_TEXTS = ["Next", "Continue to next step", "Review"]
SUBMIT_TEXTS = ["Submit application"]
MAX_STEPS = 10


def run(session, profile: dict) -> None:
    with sync_playwright() as pw:
        browser = base_handler.launch_browser(pw)
        page = browser.new_page()
        try:
            page.goto(session.job_url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(1500)

            if not base_handler.click_first_matching(page, EASY_APPLY_TEXTS):
                session.ask(
                    "Could not find an 'Easy Apply' button. If you need to log into "
                    "LinkedIn in this browser, do so now, then reply 'continue'."
                )
                base_handler.click_first_matching(page, EASY_APPLY_TEXTS)

            page.wait_for_timeout(1000)

            for _ in range(MAX_STEPS):
                base_handler.upload_resume(page, profile)
                base_handler.fill_text_inputs(page, profile, session)

                if base_handler.element_visible(page, SUBMIT_TEXTS):
                    break
                if not base_handler.click_first_matching(page, NEXT_TEXTS):
                    break
                page.wait_for_timeout(1500)

            base_handler.confirm_before_submit(session, page, SUBMIT_TEXTS)
            session.confirmation_text = "LinkedIn Easy Apply flow completed - review the screenshot before relying on it."
            session.screenshot_path = base_handler.take_screenshot(page, session)
        finally:
            browser.close()
