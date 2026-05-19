from playwright.sync_api import Page, expect


def test_login_page_loads(page: Page):
    page.goto("/login")
    expect(page).to_have_title("AgentGui")


def test_login_page_redirected_from_root(page: Page):
    page.goto("/")
    expect(page).to_have_url("http://localhost:4200/login")
    expect(page).to_have_title("AgentGui")


def test_home_page_loads(page: Page):
    page.goto("/home")
    expect(page).to_have_title("AgentGui")


def test_home_page_has_heading(page: Page):
    page.goto("/home")
    expect(page.get_by_role("heading", name="Hello Wasif")).to_be_visible()
