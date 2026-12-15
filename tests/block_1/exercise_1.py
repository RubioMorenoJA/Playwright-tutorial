"""Exercise 1."""

from playwright.sync_api import sync_playwright


PAGE = "https://github.com/RubioMorenoJA"


def main() -> None:

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=False)

        admin_context = browser.new_context()
        user_context = browser.new_context()

        admin_page = admin_context.new_page()
        user_page = user_context.new_page()

        admin_page.goto(PAGE)
        user_page.goto(PAGE)

        print("Contexts: ", len(browser.contexts))
        print("Admin pages: ", len(admin_context.pages))
        print("User pages: ", len(user_context.pages))

        admin_context.close()
        user_context.close()

        browser.close()


if __name__ == "__main__":
    main()
