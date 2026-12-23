"""Test exercise 1.

Beggining with APIRequestContext.
"""

from http import HTTPStatus
from playwright.sync_api import APIRequestContext

from tests.tools.asserts import assert_status_code


IP = "127.0.0.1"
PORT = 8080
PATH = "/api/user"
WHOLE_PATH = f"http://{IP}:{PORT}{PATH}"


def test_get_mock_request_200(api_request: APIRequestContext, mock_server: tuple[str, list]) -> None:
    """Test get data from mock server backend.

    Args:
        api_request(APIRequestContext): object to perform requests.
        mock_server(tuple): data from initialized mock server.
    """
    _, requests_log = mock_server
    response = api_request.get(PATH)
    assert response.ok, "Response is NOT OK."
    assert_status_code(HTTPStatus.OK, response.status)

    body = response.json()
    assert isinstance(body, dict)
    print(repr(body))
    print(list(requests_log))


def test_get_mock_request_404(api_request: APIRequestContext, mock_server: tuple[str, list]) -> None:
    """Test get data from mock server backend.

    Args:
        api_request(APIRequestContext): object to perform requests.
        mock_server(tuple): data from initialized mock server.
    """
    _, requests_log = mock_server
    response = api_request.get("/api")
    assert not response.ok, "Response is OK."
    assert_status_code(HTTPStatus.NOT_FOUND, response.status)
    print(list(requests_log))


def test_post_mock_request_200(api_request: APIRequestContext, mock_server: tuple[str, list]) -> None:
    """Test get data from mock server backend.

    Args:
        api_request(APIRequestContext): object to perform requests.
        mock_server(tuple): data from initialized mock server.
    """
    _, requests_log = mock_server
    body = {"name": "Bob", "email": "bob@example.com"}
    response = api_request.post(
        PATH,
        data=body,
    )
    assert response.ok, "Response is NOT OK."
    assert_status_code(HTTPStatus.CREATED, response.status)

    body = response.json()
    assert isinstance(body, dict)
    print(repr(body))
    print(list(requests_log))


def test_post_mock_request_400(api_request: APIRequestContext, mock_server: tuple[str, list]) -> None:
    """Test get data from mock server backend.

    Args:
        api_request(APIRequestContext): object to perform requests.
        mock_server(tuple): data from initialized mock server.
    """
    _, requests_log = mock_server
    body = {"name": "Bob", "age": 18}
    response = api_request.post(
        PATH,
        data=body,
    )
    assert not response.ok, "Response is OK."
    assert_status_code(HTTPStatus.BAD_REQUEST, response.status)
    print(list(requests_log))
