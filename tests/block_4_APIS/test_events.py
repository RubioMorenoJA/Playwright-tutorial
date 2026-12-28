"""Test exercise 4.

Managing events for request/response and expect_request()/expect_response().
"""

from collections.abc import Callable
from http import HTTPStatus
import logging
from playwright.sync_api import Page, expect

from tests.fixtures.settings import Settings


page_logger = logging.getLogger("pw_fw.login_page")


def ok_user_settings(settings: Callable[[str], Settings]) -> Settings:
    return settings("ok_user")


def network_events(page: Page) -> None:
    """Method to listen events and log events information.

    Args:
        page(Page): page to register events.
    """
    page.on(
        "request",
        lambda request: page_logger.info(
            f"""REQUEST:
            - Method: {request.method}.
            - URL: {request.url}.
            """),  # ruff: ignore[logging-f-string]
    )

    page.on(
        "response",
        lambda response: page_logger.info(
            f"""RESPONSE:
            - Method: {response.request.method}.
            - URL: {response.url}.
            - Status Code: {response.status}.
            """),  # ruff: ignore[logging-f-string]
    )

    page.on(
        "requestfailed",
        lambda request: page_logger.info(
            f"""REQUEST FAILED:
            - Method: {request.method}.
            - URL: {request.url}.
            """),  # ruff: ignore[logging-f-string]
    )


def test_event_catching(login_page: Page, test_settings: Callable[[str], Settings]) -> None:
    """Test to catch events.

    Args:
        login_page(Page): page object.
        test_settings(Settings): Callable to get settings bu user.
    """
    user_settings = ok_user_settings(test_settings)
    network_events(login_page)
    login_page.wait_for_load_state()
    login_page.get_by_label("username").fill(user_settings.credentials.username)
    login_page.get_by_label("password").fill(user_settings.credentials.password)
    login_page.get_by_role("button", name="Login").click()
    login_page.wait_for_load_state()
    expect(login_page.locator("#flash")).to_contain_text("You logged into a secure area!")


def test_event_catching_with_expect_request(login_page: Page, test_settings: Callable[[str], Settings]) -> None:
    """Test to catch events using expect.

    Args:
        login_page(Page): page object.
        test_settings(Settings): Callable to get settings bu user.
    """
    user_settings = ok_user_settings(test_settings)
    login_page.wait_for_load_state()
    login_page.get_by_label("username").fill(user_settings.credentials.username)
    login_page.get_by_label("password").fill(user_settings.credentials.password)
    with login_page.expect_request(
        lambda request:
            "/authenticate" in request.url
            and request.method == "POST",
        ) as request_info:
        login_page.get_by_role("button", name="Login").click()
    request = request_info.value
    page_logger.info(
        f"""EXPECTED REQUEST:
            - Method: {request.method}.
            - URL: {request.url}.
            - Resource Type: {request.resource_type}.
            - POST Data: {request.post_data if request.post_data else ""}.
        """)  # ruff: ignore[logging-f-string]
    login_page.wait_for_load_state()
    expect(login_page.locator("#flash")).to_contain_text("You logged into a secure area!")


def test_event_catching_with_expect_response(login_page: Page, test_settings: Callable[[str], Settings]) -> None:
    """Test to catch events using expect.

    Args:
        login_page(Page): page object.
        test_settings(Settings): Callable to get settings bu user.
    """
    user_settings = ok_user_settings(test_settings)
    login_page.wait_for_load_state()
    login_page.get_by_label("username").fill(user_settings.credentials.username)
    login_page.get_by_label("password").fill(user_settings.credentials.password)
    with login_page.expect_response(
        lambda response:
            "/secure" in response.url
            and response.request.method == "GET",
        ) as response_info:
        login_page.get_by_role("button", name="Login").click()
    response = response_info.value
    assert HTTPStatus.OK <= response.status < HTTPStatus.MULTIPLE_CHOICES
    page_logger.info(
        f"""EXPECTED RESPONSE:
            - Method: {response.request.method}.
            - URL: {response.url}.
            - Status Code: {response.status}.
        """)  # ruff: ignore[logging-f-string]
    login_page.wait_for_load_state()
    expect(login_page.locator("#flash")).to_contain_text("You logged into a secure area!")
