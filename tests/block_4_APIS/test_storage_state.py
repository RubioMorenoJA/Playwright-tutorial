"""Exercise to check login and reuse storage state."""

from collections.abc import Generator, Callable
import logging
from pathlib import Path
from playwright.sync_api import Browser, expect
import pytest
import re

from tests.fixtures.settings import Settings
from tests.tools.exceptions import raise_runtime_error


logger = logging.getLogger("pw_fw")
WAITING = 20000


class TestCheckW3School:
    """Class to check W3Schools website."""

    @pytest.fixture
    @classmethod
    def setup_settings(cls, test_settings: Callable[[str], Settings]) -> Settings:
        """Setup settings for class."""
        return test_settings("pope", "config_w3school.json")

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self, browser: Browser, setup_settings: Settings, test_logger: logging.LoggerAdapter)\
          -> Generator[None, object, None]:
        """Set up and tear down method."""
        test_logger.info("Test: starting.")
        self.settings = setup_settings
        self.browser = browser
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        try:
            yield
        finally:
            if getattr(self, "context", None):
                self.context.close()
            test_logger.info("Test: ending.")

    def auto_auth(self) -> None:
        """Method to reuse saved context."""
        storage_path = Path(Path(__file__).resolve().parents[2] / f"contexts/{self.settings.user}_state.json")
        if storage_path.exists():
            self.context = self.browser.new_context(
                storage_state=str(storage_path),
            )
            self.page = self.context.new_page()
        else:
            storage_path.parent.mkdir(parents=True, exist_ok=True)
            self.context = self.browser.new_context()
            try:
                self.page = self.context.new_page()
                self.auth()
                self.context.storage_state(path=str(storage_path))
            except Exception as ex:
                raise_runtime_error(ex)

    def accept_cookies(self) -> None:
        """Method to accept cookies."""
        try:
            accept_cookies_button = self.page.frame_locator("#fast-cmp-iframe").\
            get_by_role("button", name=re.compile(r"aceptar|accept", re.IGNORECASE))
            expect(accept_cookies_button).to_be_visible()
            accept_cookies_button.click()
        except Exception as ex:
            logger.info(f"Unable to accept cookies: {ex.args}")

    def auth(self) -> None:
        """Method to authenticate."""
        self.page.goto(f"{self.settings.base_url}")
        self.accept_cookies()
        sign_in_button = self.page.get_by_role("button", name="Sign In")
        expect(sign_in_button).to_be_visible()
        sign_in_button.click()
        login_form = self.page.locator("#loginFormElement")
        expect(login_form).to_be_visible()
        login_form.get_by_placeholder("Email").fill(self.settings.credentials.username)
        login_form.get_by_placeholder("Password").fill(self.settings.credentials.password)
        login_form.get_by_role("button", name="Sign In").click()
        self.page.wait_for_load_state(state="load", timeout=WAITING)
        expect(self.page).to_have_url("https://pathfinder.w3schools.com/")
        return self.page

    def test_log_into_page(self) -> None:
        """Test log into page."""
        self.auth()

    def test_go_to_dashboard(self) -> None:
        """Test to check dashboard reusing context."""
        self.auto_auth()
        self.page.goto("https://pathfinder.w3schools.com/")
        self.page.wait_for_load_state(state="load", timeout=WAITING)
        profile_button = self.page.get_by_role("button", name="Toggle profile menu")
        profile_menu = self.page.locator("#tnb-profile-dropdown")
        expect(profile_button).to_be_visible()
        profile_button.click()
        expect(profile_menu).to_be_visible()
        expect(profile_menu.locator("css=.user-name")).to_have_text("Pope Piornal")
