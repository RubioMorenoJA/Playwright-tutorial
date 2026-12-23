"""File to configure pytest."""

pytest_plugins = [
    "tests.fixtures.login",
    "tests.fixtures.mock_server",
]
