# Skill: Run Tests and Generate Report

This skill covers running the generated test suite and producing the HTML report.

## Step 1 — Run Tests

```bash
python tools/run_tests.py --tests-dir generated_tests --base-url <app_url>
```

This will:
- Install Playwright Chromium automatically if missing
- Run all `test_*.py` files in `generated_tests/`
- Write `reports/results.json` (detailed) and `reports/pytest_report.html` (pytest-html)
- Print a pass/fail summary to stdout

**Headed mode** (shows browser window — useful for debugging):
```bash
python tools/run_tests.py --tests-dir generated_tests --base-url <app_url> --headed
```

## Step 2 — Generate HTML Dashboard

```bash
python tools/generate_report.py --results reports/results.json --output reports/test_report.html
```

This produces a Bootstrap HTML dashboard with:
- Summary stats (total / passed / failed / skipped)
- Pass rate progress bar
- Duration
- Per-test result table with error details

## Interpreting Results

| return_code | Meaning |
|-------------|---------|
| 0 | All tests passed |
| 1 | Some tests failed |
| 2 | Test collection error (syntax error in test file) |
| 5 | No tests found |

## Common Failures and Fixes

**`TimeoutError: Timeout 30000ms exceeded`**
- The page took too long to load or an element wasn't found
- Check that `app_url` is correct and the app is running
- Try increasing `--timeout` in `run_tests.py`

**`Error: No test_*.py files found`**
- No test files were generated — re-run the generate step

**`playwright._impl._errors.Error: Executable doesn't exist`**
- Run: `python -m playwright install chromium`

**`ModuleNotFoundError: No module named 'playwright'`**
- Run: `pip install -r requirements.txt`

**Collection error (exit code 2)**
- Syntax error in a generated test file
- Read the failing file, fix the syntax, re-run

## Output Files

| File | Description |
|------|-------------|
| `reports/results.json` | Raw pytest JSON results (machine-readable) |
| `reports/pytest_report.html` | pytest-html report |
| `reports/test_report.html` | Custom Bootstrap dashboard |
| `screenshots/*.png` | Page screenshots from inspection phase |
