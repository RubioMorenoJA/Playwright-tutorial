"""Fixtures used for login."""

from collections.abc import Callable, Generator
from http import HTTPStatus
from pathlib import Path
from playwright.sync_api import Browser, BrowserContext, Page, expect
import pytest

from tests.fixtures.settings import Settings


@pytest.fixture
def test_settings() -> Callable[[str], Settings]:
    """Return a factory that builds Settings for a given user role.

    Args:
        user(str): the user to get credentials.
        config_file(str): the configuration file to get credentials.
    Returns: Settings object.
    """
    def _test_settings(user: str, config_file: str = "config.json") -> Settings:
        return Settings.from_config(user, config_file)
    return _test_settings


@pytest.fixture
def login_page(page: Page, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to go to login page.

    Args:
        page: page object.
        test_settings: settings object.

    Returns: The given page.
    """
    settings = test_settings("ok_user")
    page.goto(f"{settings.base_url}{settings.login_path}")

    yield page

    page.context.clear_cookies()


@pytest.fixture
def auth_ok_user(page: Page, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to auth with ok user.

    Args:
        page: page object.
        test_settings: settings object.

    Returns: The given page logged into.
    """
    settings = test_settings("ok_user")
    page.goto(f"{settings.base_url}{settings.login_path}")
    username_input = page.get_by_role("textbox", name="username")
    password_input = page.get_by_role("textbox", name="password")
    login_button = page.get_by_role("button", name="Login")
    successful_message = page.locator("#flash")
    username_input.fill(settings.credentials.username)
    password_input.fill(settings.credentials.password)
    login_button.click()
    expect(successful_message).to_contain_text("You logged into a secure area!")

    yield page

    page.context.clear_cookies()


def auth(page: Page, settings: Settings) -> Page:
    """Method to perform log in based on settings.

    Args:
        page: page object.
        settings: settings object.

    Returns: The given page logged into.
    """
    response = page.request.post(
            url=f"{settings.base_url}{settings.auth_path}",
            data={
                "username": settings.credentials.username,
                "password": settings.credentials.password,
            },
    )
    assert response.ok
    assert response.status == HTTPStatus.OK
    return page


@pytest.fixture
def auth_admin(page: Page, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to auth with admin user.

    Args:
        page: page object.
        test_settings: settings object.

    Returns: The given page logged into.
    """
    yield auth(page, test_settings("admin"))

    page.context.clear_cookies()


@pytest.fixture
def auth_user(page: Page, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to auth with normal user.

    Args:
        page: page object.
        test_settings: settings object.

    Returns: The given page logged into.
    """
    yield auth(page, test_settings("user"))

    page.context.clear_cookies()


@pytest.fixture
def auth_readonly(page: Page, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to auth with readonly user.

    Args:
        page: page object.
        test_settings: settings object.

    Returns: The given page logged into.
    """
    yield auth(page, test_settings("readonly"))

    page.context.clear_cookies()


def reuse_auth(browser: Browser, settings: Settings) -> Generator[BrowserContext, None, None]:
    """Method to perform log in or reuse context data based on settings.

    Args:
        browser(Browser): browser object.
        settings(Settings): settings object.

    Returns: context to reuse data.
    """
    storage_path = Path(Path(__file__).resolve().parents[2] / f"contexts/{settings.user}_state.json")
    if storage_path.exists():
        context = browser.new_context(
            storage_state=str(storage_path),
        )
    else:
        storage_path.parent.mkdir(parents=True, exist_ok=True)
        context = browser.new_context()
        bootstrap_page = context.new_page()
        try:
            auth(bootstrap_page, settings)
            context.storage_state(path=str(storage_path))
        finally:
            bootstrap_page.close()
    try:
        yield context
    finally:
        context.close()


@pytest.fixture(scope="module")
def reuse_admin_auth(browser: Browser, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to reuse auth with admin user.

    Args:
        browser(Browser): browser object.
        test_settings(Callable): to get settings object.
    Returns: a new page with authenticated data.
    """
    with reuse_auth(browser, test_settings("admin")) as context:
        yield context.new_page()


@pytest.fixture(scope="module")
def reuse_user_auth(browser: Browser, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to reuse auth with admin user.

    Args:
        browser(Browser): browser object.
        test_settings(Callable): to get settings object.
    Returns: a new page with authenticated data.
    """
    with reuse_auth(browser, test_settings("user")) as context:
        yield context.new_page()


@pytest.fixture(scope="module")
def reuse_readonly_auth(browser: Browser, test_settings: Callable[[str], Settings]) -> Generator[Page, None, None]:
    """Fixture to reuse auth with admin user.

    Args:
        browser(Browser): browser object.
        test_settings(Callable): to get settings object.
    Returns: a new page with authenticated data.
    """
    with reuse_auth(browser, test_settings("readonly")) as context:
        yield context.new_page()
