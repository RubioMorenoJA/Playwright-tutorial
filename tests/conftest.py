"""File to configure pytest."""

pytest_plugins = [
    "tests.fixtures.login",
    "tests.fixtures.logging_setup",
    "tests.fixtures.mock_server",
]
