"""Request interceptions.

Methods used to intercept and manage requests.
"""

import json
from http import HTTPStatus
from playwright.sync_api import Route


def mock_user(route: Route) -> None:
    """Intercept a request and returns an user.

    Args:
        route(Route): request to intercept and manage.
    """
    user = {"id": 2, "name": "Bob", "email": "bob2@example.com"}

    route.fulfill(
        status=HTTPStatus.OK,
        headers={
            **route.request.headers,
            "x-test-environment": "Fullfill",
        },
        content_type="application/json",
        body=json.dumps(user),
    )


def mock_return_code_responses(route: Route) -> None:
    """Intercept only requests with header x-return-code and manage to return that code.

    Args:
        route(Route): request to intercept and manage.
    """
    if (return_code := route.request.headers.get("x-return-code", None)):
        headers = route.request.headers
        body = {"url": route.request.url}
        try:
            return_code = int(return_code)
        except:  # ruff: ignore[bare-except]
            return_code = HTTPStatus.UNAVAILABLE_FOR_LEGAL_REASONS
            headers["x-return-key"] = "BAD_STATUS_CODE_SENT"
            body["error_key"] = "BAD_STATUS_CODE_SENT: unable to convert to int."
        if return_code == HTTPStatus.BAD_REQUEST:
            headers["x-return-key"] = "BAD_REQUEST"
            body["error_key"] = "BAD_REQUEST"
        elif return_code == HTTPStatus.UNAUTHORIZED:
            headers["x-return-key"] = "UNAUTHORIZED"
            body["error_key"] = "UNAUTHORIZED"
        elif return_code == HTTPStatus.FORBIDDEN:
            headers["x-return-key"] = "FORBIDDEN"
            body["error_key"] = "FORBIDDEN"
        elif return_code == HTTPStatus.INTERNAL_SERVER_ERROR:
            headers["x-return-key"] = "INTERNAL_SERVER_ERROR"
            body["error_key"] = "INTERNAL_SERVER_ERROR"
        route.fulfill(
            status=return_code,
            headers=headers,
            body=json.dumps(body),
        )
    else:
        route.continue_()


def mock_intercept_request(route: Route) -> None:
    """Intercept only requests with header x-intercept.

    Intercept only requests with header x-intercept and manage them to return front request and backend response data.

    Args:
        route(Route): request to intercept and manage.
    """
    if route.request.headers.get("x-intercept", None):
        request_data = {
            "method": route.request.method,
            "url": route.request.url,
            "payload": route.request.post_data,
        }
        response_fetch = route.fetch()
        response_data = {
            "status": response_fetch.status,
            "headers": {
                **response_fetch.headers,
                "X-Test-Environment": "automation",
            },
            "body": response_fetch.text(),
        }
        response = {
            "request_data": request_data,
            "response_data": response_data,
        }
        route.fulfill(
            status=HTTPStatus.OK,
            headers={
                **response_fetch.headers,
                "X-Test-Environment": "automation",
                "x-intercept": "intercepted",
            },
            body=json.dumps(response),
        )
    else:
        route.continue_()
