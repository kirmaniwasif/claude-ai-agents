# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Project Does

This is a **UI test automation agent** driven by Claude Code. When asked to run the test workflow, Claude Code:
1. Reads `config.md` to get the app URL and source code directory
2. Analyzes the source code to understand UI structure
3. Inspects the live app with Playwright to extract real elements
4. Generates `pytest-playwright` test files in `generated_tests/`
5. Runs the tests and produces an HTML report in `reports/`

**No Anthropic SDK required** — Claude Code itself is the agent. The `tools/` scripts are invoked via Bash.

## Setup

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

## Running the Agent

**Interactive (recommended):**
```bash
claude   # then type: "Run the UI test automation workflow"
```

**One-shot (fully autonomous, no prompts):**
```bash
claude -p "Run the complete UI test automation workflow from CLAUDE.md. Work autonomously without stopping."
```

**Run via shell script:**
```bash
./run.sh
```

## Running Tests Manually

```bash
# Run all generated tests
pytest generated_tests/ --base-url=https://your-app.com -v

# Run a single test file
pytest generated_tests/test_login.py --base-url=https://your-app.com -v

# Run with browser visible
pytest generated_tests/ --base-url=https://your-app.com --headed

# Regenerate the HTML report from existing results
python tools/generate_report.py --results reports/results.json
```

## Architecture

### Tools (`tools/`) — Python scripts invoked via Bash

| Script | Purpose |
|--------|---------|
| `tools/inspect_page.py` | Playwright headless inspector → prints JSON with title, forms, buttons, links |
| `tools/run_tests.py` | Runs pytest-playwright suite → writes `reports/results.json` + `reports/pytest_report.html` |
| `tools/generate_report.py` | Reads `results.json` → writes Bootstrap HTML dashboard to `reports/test_report.html` |

### Skills (`skills/`) — Markdown procedure docs

| Doc | Covers |
|----|--------|
| `skills/analyze_app.md` | How to read config, scan source code, and inspect live pages |
| `skills/generate_tests.md` | pytest-playwright conventions, locator strategies, test categories |
| `skills/run_and_report.md` | Running tests, interpreting results, fixing common failures |

### Config (`config.md`)
User-editable markdown file with `app_url`, `source_dir`, `tests_dir`, `reports_dir`.

### Output Directories

| Directory | Contents |
|-----------|---------|
| `generated_tests/` | `test_*.py` files written by Claude Code |
| `reports/` | `results.json`, `pytest_report.html`, `test_report.html` |
| `screenshots/` | Page screenshots from Playwright inspection |

---

## Test Automation Workflow

**When asked to run the test automation, follow all steps below autonomously. Do not stop or ask questions.**

Read `skills/analyze_app.md`, `skills/generate_tests.md`, and `skills/run_and_report.md` for detailed guidance on each phase.

---

### Phase 1: Read Configuration

Read `config.md`. Extract values that appear on the line after each `##` heading:

```
app_url    → the base URL to test (strip trailing slash)
source_dir → path to source code directory
tests_dir  → where to write tests (default: ./generated_tests)
reports_dir → where to write reports (default: ./reports)
```

Create output directories if they don't exist:
```bash
mkdir -p generated_tests reports screenshots
```

---

### Phase 2: Analyze Source Code

List source files in `source_dir`:
```bash
find <source_dir> -type f \( -name "*.tsx" -o -name "*.jsx" -o -name "*.ts" -o -name "*.js" \
  -o -name "*.vue" -o -name "*.html" -o -name "*.py" -o -name "*.svelte" \) \
  ! -path "*/node_modules/*" ! -path "*/.git/*" ! -path "*/dist/*" \
  ! -path "*/build/*" ! -path "*/__pycache__/*" ! -path "*/.next/*" \
  | head -80
```

Read key files — prioritize: routing/page definitions, layout/nav components, form components, authentication files. Read enough files (typically 10–20) to understand all pages, user flows, and form fields.

---

### Phase 3: Inspect Live UI

Inspect the main page:
```bash
python tools/inspect_page.py --url <app_url> --screenshot homepage.png
```

From the JSON output's `all_hrefs`, identify internal links (start with `app_url` or `/`). For each internal link (up to 10 pages total):
```bash
python tools/inspect_page.py --url <full_url> --screenshot <page_name>.png
```

Collect all page info: titles, forms, buttons, nav links.

---

### Phase 4: Generate Test Files

Using the analysis from Phases 2 and 3, write pytest-playwright test files. Read `skills/generate_tests.md` for full conventions.

Create at minimum:
- `generated_tests/test_pages.py` — page load tests for every discovered page
- `generated_tests/test_navigation.py` — navigation link tests
- `generated_tests/test_forms.py` — form interaction tests (if forms exist)
- `generated_tests/test_auth.py` — login/logout tests (if auth exists)
- `generated_tests/test_ui_elements.py` — key element visibility tests

Write each file directly to disk. Aim for 5–10 test files, 3–8 tests each.

**Test file template:**
```python
from playwright.sync_api import Page, expect


def test_<feature>_<expected>(page: Page):
    page.goto("/path")
    expect(page).to_have_title("...")
    expect(page.get_by_role("heading", name="...")).to_be_visible()
```

Use relative paths in `page.goto()` — pytest-playwright appends them to `--base-url`.

---

### Phase 5: Run Tests

```bash
python tools/run_tests.py --tests-dir generated_tests --base-url <app_url>
```

If you see exit code 2 (collection error): read the failing test file, fix any syntax errors, re-run.

---

### Phase 6: Generate Report

```bash
python tools/generate_report.py --results reports/results.json --output reports/test_report.html
```

Then summarize results for the user:
- Total / Passed / Failed / Skipped counts
- Pass rate %
- Path to `reports/test_report.html`
- List any failed tests with their error messages
