"""Example 1.

Exercise to practice with elements.
"""

from playwright.sync_api import sync_playwright


PAGE = "https://the-internet.herokuapp.com/login"


def main() -> None:

    with sync_playwright() as playwright:

        try:
            browser = playwright.chromium.launch(headless=False)
            # TODO(Julio): fill the logic
        finally:
            browser.close()


if __name__ == "__main__":
    main()
