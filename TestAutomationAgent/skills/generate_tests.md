# Skill: Generate Tests

This skill covers writing pytest-playwright test files based on the app analysis.

## Test File Conventions

```python
from playwright.sync_api import Page, expect

def test_descriptive_name(page: Page):
    page.goto("/path")          # relative URL — pytest-playwright uses --base-url
    expect(page).to_have_title("Expected Title")
    expect(page.get_by_role("heading", name="...")).to_be_visible()
```

**Preferred locators (in order):**
1. `page.get_by_role("button", name="Submit")` — semantic role
2. `page.get_by_label("Email")` — label text
3. `page.get_by_placeholder("Enter email")` — placeholder
4. `page.get_by_text("Click here")` — visible text
5. `page.get_by_test_id("submit-btn")` — data-testid attribute
6. `page.locator("css-selector")` — last resort

**Assertions:**
- `expect(locator).to_be_visible()`
- `expect(locator).to_have_text("...")`
- `expect(page).to_have_url("...")`
- `expect(page).to_have_title("...")`
- `expect(locator).to_be_enabled()`
- `expect(locator).to_have_value("...")`

## Test Categories to Generate

### 1. Page Load Tests (`test_pages.py`)
For every discovered page:
```python
def test_homepage_loads(page: Page):
    page.goto("/")
    expect(page).to_have_title(...)
    expect(page.get_by_role("heading", level=1)).to_be_visible()
```

### 2. Navigation Tests (`test_navigation.py`)
For every nav link discovered:
```python
def test_nav_to_about(page: Page):
    page.goto("/")
    page.get_by_role("link", name="About").click()
    expect(page).to_have_url(re.compile(r".*/about.*"))
```

### 3. Form Tests (`test_forms.py`)
For every form discovered:
```python
def test_contact_form_validation(page: Page):
    page.goto("/contact")
    page.get_by_role("button", name="Submit").click()
    # expect validation errors to appear

def test_contact_form_submission(page: Page):
    page.goto("/contact")
    page.get_by_label("Name").fill("Test User")
    page.get_by_label("Email").fill("test@example.com")
    page.get_by_role("button", name="Submit").click()
    expect(page.get_by_text("success", case_sensitive=False)).to_be_visible()
```

### 4. Authentication Tests (`test_auth.py`) — if login exists
```python
def test_login_page_loads(page: Page):
    page.goto("/login")
    expect(page.get_by_label("Email")).to_be_visible()
    expect(page.get_by_label("Password")).to_be_visible()

def test_login_with_invalid_credentials(page: Page):
    page.goto("/login")
    page.get_by_label("Email").fill("bad@example.com")
    page.get_by_label("Password").fill("wrongpassword")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_text("invalid", case_sensitive=False)).to_be_visible()
```

### 5. UI Element Tests (`test_ui_elements.py`)
Verify key elements exist on each page.

## File Organization

- One test file per feature/page
- File naming: `test_<feature>.py` (e.g., `test_login.py`, `test_dashboard.py`)
- Use descriptive test names: `test_<what>_<expected_behavior>`
- Group 3–8 related tests per file

## Writing to Disk

Write each test file with:
```bash
# Claude Code uses the Write tool directly
# File path: generated_tests/test_<name>.py
```

Always create `generated_tests/` directory if it doesn't exist.
