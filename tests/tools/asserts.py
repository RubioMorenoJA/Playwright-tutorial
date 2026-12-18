"""Assert tools."""


def assert_text(element_name: str, expected_text: str, current_text: str) -> None:
    assert expected_text == current_text, f"Unexpected {element_name}: '{expected_text}'/'{current_text}'"
