from playwright.sync_api import Page, expect


def test_login_button_navigates_to_home(page: Page):
    page.goto("/login")
    page.get_by_placeholder("Enter username").fill("anyuser")
    page.get_by_placeholder("Enter password").fill("anypass")
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url("http://localhost:4200/home")


def test_root_redirects_to_login(page: Page):
    page.goto("/")
    expect(page).to_have_url("http://localhost:4200/login")


def test_login_without_credentials_navigates_to_home(page: Page):
    page.goto("/login")
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url("http://localhost:4200/home")
