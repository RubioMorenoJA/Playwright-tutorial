"""Exercise 1.

Context management.
"""

from playwright.sync_api import sync_playwright

GITHUB = "https://github.com/RubioMorenoJA"
RUFF = "https://docs.astral.sh/ruff/rules/undocumented-public-module/"


def main() -> None:

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=False)

        context_1 = browser.new_context()
        context_2 = browser.new_context()
        context_3 = browser.new_context()

        context_1_github = context_1.new_page()
        context_1_ruff = context_1.new_page()

        context_2_github = context_2.new_page()

        context_3_ruff = context_3.new_page()

        context_1_github.goto(GITHUB)
        context_1_ruff.goto(RUFF)
        context_2_github.goto(GITHUB)
        context_3_ruff.goto(RUFF)

        print("Contexts: ", len(browser.contexts))
        print("Pages: ", len(context_1.pages) + len(context_2.pages) + len(context_3.pages))

        context_1.close()
        context_2.close()
        context_3.close()

        browser.close()


if __name__ == "__main__":
    main()
