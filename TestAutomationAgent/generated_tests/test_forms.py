from playwright.sync_api import Page, expect


def test_login_form_username_input_visible(page: Page):
    page.goto("/login")
    username_field = page.get_by_placeholder("Enter username")
    expect(username_field).to_be_visible()


def test_login_form_password_input_visible(page: Page):
    page.goto("/login")
    password_field = page.get_by_placeholder("Enter password")
    expect(password_field).to_be_visible()


def test_login_form_username_accepts_input(page: Page):
    page.goto("/login")
    username_field = page.get_by_placeholder("Enter username")
    username_field.fill("testuser")
    expect(username_field).to_have_value("testuser")


def test_login_form_password_accepts_input(page: Page):
    page.goto("/login")
    password_field = page.get_by_placeholder("Enter password")
    password_field.fill("secret123")
    expect(password_field).to_have_value("secret123")


def test_login_form_password_is_masked(page: Page):
    page.goto("/login")
    password_field = page.get_by_placeholder("Enter password")
    assert password_field.get_attribute("type") == "password"


def test_login_button_is_enabled(page: Page):
    page.goto("/login")
    expect(page.get_by_role("button", name="Login")).to_be_enabled()
