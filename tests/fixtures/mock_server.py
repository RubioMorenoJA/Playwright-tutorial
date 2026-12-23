"""Fixtures used to mock server and test api requests and responses."""

from collections.abc import Generator
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import pytest
from playwright.sync_api import APIRequestContext, Playwright
import threading


IP = "127.0.0.1"
PATH = "/api/user"


class MockHandler(BaseHTTPRequestHandler):
    """Class to mock server."""

    def do_GET(self):
        """Method to simulate get request/response."""
        self.server.requests_log.append({
            "method": "POST",
            "path": self.path,
            "headers": dict(self.headers),
        })

        if self.path == PATH:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps({"id": 1, "name": "Pope", "email": "pope@example.com"}).encode(encoding="utf-8"),
            )
        else:
            self.send_response(HTTPStatus.NOT_FOUND)
            self.end_headers()

    def do_POST(self):
        """Method to simulate post request/response."""
        # Read the body based of its Content-Length
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length)
        body = json.loads(raw_body) if raw_body else None

        # Save request data
        self.server.requests_log.append({
            "method": "POST",
            "path": self.path,
            "headers": dict(self.headers),
            "json": body,
        })

        if body is None or not ("name" in body and "email" in body):
            self.send_response(HTTPStatus.BAD_REQUEST)
            self.end_headers()
        elif self.path == PATH:
            self.send_response(HTTPStatus.CREATED)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps({"id": 2, "name": body["name"], "email": body["email"]}).encode(encoding="utf-8"),
            )
        else:
            self.send_response(HTTPStatus.FORBIDDEN)
            self.end_headers()


@pytest.fixture
def mock_server():
    """Method to mock server requests/responses."""
    server = HTTPServer((IP, 0), MockHandler)
    server.requests_log = []
    port = server.server_address[1]

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://{IP}:{port}", server.requests_log

    server.shutdown()
    server.server_close()


@pytest.fixture
def api_request(playwright: Playwright, mock_server: tuple[str, list]) -> Generator[APIRequestContext, None, None]:
    """Method to create a new request context to perform requests to mock server.

    Args:
        playwright(Playwright): object to get the new context.
        mock_server(tuple): data from initialized mock server.
    Returns: an APIRequestContext generator.
    """
    base_url, requests_log = mock_server
    print(list(requests_log))
    request = playwright.request.new_context(
        base_url=base_url,
        extra_http_headers={
            "Accept": "application/json",
        },
    )

    yield request

    request.dispose()
