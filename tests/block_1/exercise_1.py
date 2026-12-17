"""Exercise 1.

Context management.
"""

from playwright.sync_api import sync_playwright

GITHUB = "https://github.com/RubioMorenoJA"
RUFF = "https://docs.astral.sh/ruff/rules/undocumented-public-module/"


def main() -> None:

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=False)
        contexts = []

        try:

            contexts = [browser.new_context() for _ in range(3)]
            context_1_github = contexts[0].new_page()
            context_1_ruff = contexts[0].new_page()

            context_2_github = contexts[1].new_page()

            context_3_ruff = contexts[2].new_page()

            context_1_github.goto(GITHUB)
            context_1_ruff.goto(RUFF)
            context_2_github.goto(GITHUB)
            context_3_ruff.goto(RUFF)

            print("Contexts: ", len(contexts))
            print("Pages: ", sum(len(context.pages) for context in contexts))

        finally:

            for context in contexts:
                context.close()

            browser.close()


if __name__ == "__main__":
    main()
