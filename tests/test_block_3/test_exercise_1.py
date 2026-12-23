"""Test exercise 1.

Beggining with pytest and use of fixtures.
"""

from playwright.sync_api import Page, expect

from tests.fixtures.settings import Settings
from tests.tools.asserts import assert_text


def test_check_login_page(login_page: Page) -> None:
    """Test to check login page.

    Args:
        login_page: the login page to check elements.
    """
    header = login_page.locator("xpath=/html/body/div[2]/div/div/h2")
    username_label = login_page.locator("xpath=/html/body/div[2]/div/div/form/div[1]/div/label")
    password_label = login_page.locator("xpath=/html/body/div[2]/div/div/form/div[2]/div/label")
    login_button = login_page.locator("xpath=/html/body/div[2]/div/div/form/button")

    expect(header).to_be_visible()
    assert_text("header", "Login Page", header.text_content())
    expect(username_label).to_be_visible()
    assert_text("username label", "Username", username_label.text_content())
    expect(password_label).to_have_text("Password")
    expect(login_button).to_have_text("Login")
    print("Login page checked and ok.")


def test_check_login(login_page: Page, test_settings: Settings) -> None:
    """Test to check the login.

    Args:
        login_page: the login page to log into.
        test_settings: the settings for ok user.
    """
    username_input = login_page.get_by_role("textbox", name="username")
    password_input = login_page.get_by_role("textbox", name="password")
    login_button = login_page.get_by_role("button", name="Login")
    successful_message = login_page.locator("#flash")
    username_input.fill(test_settings.credentials.username)
    password_input.fill(test_settings.credentials.password)
    login_button.click()
    expect(successful_message).to_contain_text("You logged into a secure area!")
    print("Login performed")


def test_check_user_page(auth_ok_user: Page) -> None:
    """Test to verify the user page once the user has successfully logged in.

    Args:
        auth_ok_user: The page that appears after you log in successfully.
    """
    page_content = auth_ok_user.locator("#content")
    expect(page_content.get_by_role("heading", level=2)).to_contain_text("Secure Area")
    expect(page_content.get_by_role("link", name="Logout")).to_contain_text("Logout")
    print("Auth page checked and ok.")


def test_check_user_logout(auth_ok_user: Page) -> None:
    """Test to verify the user can log out.

    Args:
        auth_ok_user: The page that appears after you log in successfully.
    """
    page_content = auth_ok_user.locator("#content")
    logout_button = page_content.get_by_role("link", name="Logout")
    expect(logout_button).to_be_enabled()
    logout_button.click()

    login_page_header = auth_ok_user.locator("xpath=/html/body/div[2]/div/div/h2")
    expect(login_page_header).to_have_text("Login Page")
    print("Logout performed.")
