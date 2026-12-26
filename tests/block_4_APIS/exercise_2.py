"""Test exercise 2.

Intercepting requests from frontend to backend.
"""

from http import HTTPStatus
import logging
from playwright.sync_api import Page

from tests.tools.asserts import assert_status_code, assert_contains, assert_key_value
from tests.tools.request_interceptions import mock_user, mock_return_code_responses, mock_intercept_request


BASE_URL = "https://the-internet.herokuapp.com"

page_logger = logging.getLogger("pw_fw.login_page")


def test_mock_user(login_page: Page) -> None:
    """Test to intercept request getting /users.

    Args::
        login_page: the page to test interceptions.
    """
    login_page.route("**/users", mock_user)
    response = login_page.goto(f"{BASE_URL}/users")
    assert response, "Response is None."
    data = response.json()
    assert response.status == HTTPStatus.OK
    assert_contains("x-test-environment", response.headers)
    assert_key_value("x-test-environment", "Fullfill", response.headers)
    assert_contains("name", data)
    assert_key_value("name", "Bob", data)


def test_return_code_responses_403(login_page: Page) -> None:
    """Test to intercept request sending error code in header 'x-return-code'.

    Args::
        login_page: the page to test interceptions.
    """
    login_page.route("**/return-code", mock_return_code_responses)
    login_page.set_extra_http_headers({"x-return-code": str(HTTPStatus.FORBIDDEN)})
    response = login_page.goto(f"{BASE_URL}/return-code")
    assert response, "Response is None."
    assert_status_code(HTTPStatus.FORBIDDEN, response.status)
    assert_contains("x-return-key", response.headers)
    assert_key_value("x-return-key", "FORBIDDEN", response.headers)
    assert_contains("error_key", response.json())
    assert_key_value("error_key", "FORBIDDEN", response.json())


def test_return_code_responses_500(login_page: Page) -> None:
    """Test to intercept request sending error code in header 'x-return-code'.

    Args::
        login_page: the page to test interceptions.
    """
    login_page.route("**/return-code", mock_return_code_responses)
    login_page.set_extra_http_headers({"x-return-code": str(HTTPStatus.INTERNAL_SERVER_ERROR)})
    response = login_page.goto(f"{BASE_URL}/return-code")
    assert response, "Response is None."
    assert_status_code(HTTPStatus.INTERNAL_SERVER_ERROR, response.status)
    assert_contains("x-return-key", response.headers)
    assert_key_value("x-return-key", "INTERNAL_SERVER_ERROR", response.headers)
    assert_contains("error_key", response.json())
    assert_key_value("error_key", "INTERNAL_SERVER_ERROR", response.json())


def test_intercept_request_with_header(login_page: Page, test_logger: logging.LoggerAdapter) -> None:
    """Test to intercept request using header 'x-intercept'.

    Args::
        login_page: the page to test interceptions.
    """
    test_logger.info("Test: test_intercept_request_with_header.")
    login_page.route("**/intercept", mock_intercept_request)
    login_page.set_extra_http_headers({"x-intercept": "intercept"})
    page_logger.debug("Going to website.")
    response = login_page.goto(f"{BASE_URL}/intercept")
    assert response, "Response is None"
    assert_status_code(HTTPStatus.OK, response.status)
    assert_contains("x-intercept", response.headers)
    assert_key_value("x-intercept", "intercepted", response.headers)
    test_logger.info("Response data:\n%s", response.json())
