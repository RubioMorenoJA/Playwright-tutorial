"""Fixtures used for login."""

from collections.abc import Generator
from playwright.sync_api import Page, expect
import pytest

from tests.fixtures.settings import Settings


@pytest.fixture
def test_settings(user: str = "ok_user") -> Settings:  # ruff: ignore[pytest-parameter-with-default-value]
    """Fixture to get settings by user.

    Args:
        user(str): the user to get credentials.
    Returns: Settings object.
    """
    return Settings.from_config(user)


@pytest.fixture
def login_page(page: Page, test_settings: Settings) -> Generator[Page, None, None]:
    """Fixture to go to login page.

    Args:
        page: page object.
        test_settings: settings object.

    Returns: The given page.
    """
    page.goto(f"{test_settings.base_url}{test_settings.login_url}")

    yield page

    page.context.clear_cookies()


@pytest.fixture
def auth_ok_user(page: Page, test_settings: Settings) -> Generator[Page, None, None]:
    """Fixture to auth with ok user.

    Args:
        page: page object.
        test_settings: settings object.

    Returns: The given page logged into.
    """
    page.goto(f"{test_settings.base_url}{test_settings.login_url}")
    username_input = page.get_by_role("textbox", name="username")
    password_input = page.get_by_role("textbox", name="password")
    login_button = page.get_by_role("button", name="Login")
    successful_message = page.locator("#flash")
    username_input.fill(test_settings.credentials.username)
    password_input.fill(test_settings.credentials.password)
    login_button.click()
    expect(successful_message).to_contain_text("You logged into a secure area!")

    yield page

    page.context.clear_cookies()
