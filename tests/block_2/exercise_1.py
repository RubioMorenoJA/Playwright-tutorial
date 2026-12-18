"""Example 1.

Exercise to practice with elements:
- Go to https://the-internet.herokuapp.com/secure
- Check login page
- Perform login
- Check successful login
"""

from playwright.sync_api import sync_playwright
from playwright.sync_api import Page, expect

from tests.tools.asserts import assert_text


PAGE = "https://the-internet.herokuapp.com/login"
USERNAME = "tomsmith"
PASSWORD = "SuperSecretPassword!"


def check_login_page(page: Page) -> Page:

    # practicing with xpath/css locators
    header = page.locator("xpath=/html/body/div[2]/div/div/h2")
    username_label = page.locator("xpath=/html/body/div[2]/div/div/form/div[1]/div/label")
    password_label = page.locator("xpath=/html/body/div[2]/div/div/form/div[2]/div/label")
    login_button = page.locator("xpath=/html/body/div[2]/div/div/form/button")
    # we work with two types of checking
    # expect to be visible and then get the text
    expect(header).to_be_visible()
    assert_text("header", "Login Page", header.text_content())
    expect(username_label).to_be_visible()
    assert_text("username label", "Username", username_label.text_content())
    # expect that text is the correct one
    expect(password_label).to_have_text("Password")
    expect(login_button).to_have_text("Login")
    print("Login page checked and ok.")
    return page


def login(page: Page) -> Page:

    # practicing with native playwright locators
    username_input = page.get_by_role("textbox", name="username")
    password_input = page.get_by_role("textbox", name="password")
    login_button = page.get_by_role("button", name="Login")
    successful_message = page.locator("#flash")
    username_input.fill(USERNAME)
    password_input.fill(PASSWORD)
    login_button.click()
    expect(successful_message).to_contain_text("You logged into a secure area!")
    print("Login performed")
    return page


def main() -> None:

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(
            headless=False,
        )
        browser_context = browser.new_context()
        try:
            login_page = browser_context.new_page()
            login_page.goto(PAGE)
            login_page.screenshot(path="debug.png")
            check_login_page(login_page)
            login(login_page)
        except Exception as ex:
            print(f"Exception: {type(ex).__name__}")
            print(f"Arguments: \n\t{ex.args}")
            print(f"Traceback: \n\t{ex.traceback}")
        finally:
            browser_context.close()
            browser.close()


if __name__ == "__main__":
    main()
