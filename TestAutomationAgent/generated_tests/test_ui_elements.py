from playwright.sync_api import Page, expect


def test_login_card_visible(page: Page):
    page.goto("/login")
    expect(page.locator("mat-card")).to_be_visible()


def test_login_button_visible_and_enabled(page: Page):
    page.goto("/login")
    btn = page.get_by_role("button", name="Login")
    expect(btn).to_be_visible()
    expect(btn).to_be_enabled()


def test_home_heading_visible(page: Page):
    page.goto("/home")
    expect(page.get_by_role("heading", name="Hello Wasif", level=1)).to_be_visible()


def test_home_open_dialog_link_visible(page: Page):
    page.goto("/home")
    expect(page.get_by_text("Open Dialog")).to_be_visible()


def test_home_dialog_opens_on_click(page: Page):
    page.goto("/home")
    page.get_by_text("Open Dialog").click()
    expect(page.get_by_role("heading", name="Dialog")).to_be_visible()
    expect(page.get_by_text("Hello Dialog")).to_be_visible()


def test_home_dialog_close_button_works(page: Page):
    page.goto("/home")
    page.get_by_text("Open Dialog").click()
    expect(page.get_by_role("button", name="Close")).to_be_visible()
    page.get_by_role("button", name="Close").click()
    expect(page.get_by_text("Hello Dialog")).not_to_be_visible()
