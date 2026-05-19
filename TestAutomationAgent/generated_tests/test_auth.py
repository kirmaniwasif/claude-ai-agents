from playwright.sync_api import Page, expect


def test_login_page_shows_username_field(page: Page):
    page.goto("/login")
    expect(page.get_by_placeholder("Enter username")).to_be_visible()


def test_login_page_shows_password_field(page: Page):
    page.goto("/login")
    expect(page.get_by_placeholder("Enter password")).to_be_visible()


def test_login_page_shows_login_button(page: Page):
    page.goto("/login")
    expect(page.get_by_role("button", name="Login")).to_be_visible()


def test_login_with_credentials_reaches_home(page: Page):
    page.goto("/login")
    page.get_by_placeholder("Enter username").fill("wasif")
    page.get_by_placeholder("Enter password").fill("password123")
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url("http://localhost:4200/home")
    expect(page.get_by_role("heading", name="Hello Wasif")).to_be_visible()


def test_home_page_accessible_directly(page: Page):
    page.goto("/home")
    expect(page.get_by_role("heading", name="Hello Wasif")).to_be_visible()
