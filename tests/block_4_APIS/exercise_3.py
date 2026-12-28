"""Exercise 3.

Script to practice with storage_state.
"""

from playwright.sync_api import sync_playwright
from playwright.sync_api import expect


BASE_URL = "https://example.com"
LOGIN_PATH = "/login"
AUTHENTICATE_PATH = "/auth"
DASHBOARD_PATH = "/dashboard"
USERNAME = "username"
PASSWORD = "password"
STORAGE_STATE_FILE = "auth_state.json"


def main() -> None:
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=False)
            browser_context = browser.new_context()
            page = browser_context.new_page()
            page.goto(f"{BASE_URL}{LOGIN_PATH}")
            page.request.post(
                f"{BASE_URL}{AUTHENTICATE_PATH}",
                data={
                    "username": USERNAME,
                    "password": PASSWORD,
                },
            )
            browser_context.storage_state(path=STORAGE_STATE_FILE)
            new_browser_context = browser.new_context(storage_state=STORAGE_STATE_FILE)
            new_page = new_browser_context.new_page()
            new_page.goto(f"{BASE_URL}{DASHBOARD_PATH}")
            expect(new_page.get_by_label("Dashboard")).to_be_visible()
        finally:
            try:
                browser_context.close()
                new_browser_context.close()
            finally:
                browser.close()
