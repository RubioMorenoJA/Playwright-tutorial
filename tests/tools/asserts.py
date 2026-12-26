"""Assert tools."""

from collections.abc import Mapping
from typing import Any


def assert_text(element_name: str, expected_text: str, current_text: str) -> None:
    assert expected_text == current_text, f"Unexpected {element_name}: '{expected_text}'/'{current_text}'"


def assert_contains(key: str, container: Mapping[str, Any]) -> None:
    assert key in container, f"The key '{key}' does not exist."


def assert_key_value(key: str, value: Any, container: Mapping[str, Any]) -> None:  # ruff: ignore[any-type]
    assert container[key] == value, f"Unexpected value for '{key}': '{value}'/'{container[key]}'."


def assert_status_code(expected: int, current: int) -> None:
    assert current == expected, f"Unexpected Status Code: '{expected}'/'{current}"
