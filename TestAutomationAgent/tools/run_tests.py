#!/usr/bin/env python3
"""
Tool: Run pytest-playwright test suite and output results summary.

Installs Chromium browser automatically if missing.
Generates reports/pytest_report.html and reports/results.json.

Usage:
    python tools/run_tests.py --tests-dir generated_tests --base-url https://example.com
    python tools/run_tests.py --tests-dir generated_tests --base-url https://example.com --headed
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def run_tests(tests_dir: str, base_url: str, headed: bool = False) -> dict:
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    tests_path = Path(tests_dir)
    if not tests_path.exists():
        return {"error": f"Tests directory not found: {tests_dir}"}

    test_files = list(tests_path.glob("test_*.py"))
    if not test_files:
        return {"error": f"No test_*.py files found in {tests_dir}"}

    _ensure_chromium()

    json_report = reports_dir / "results.json"
    html_report = reports_dir / "pytest_report.html"

    cmd = [
        sys.executable, "-m", "pytest",
        str(tests_path),
        f"--base-url={base_url}",
        f"--html={html_report}",
        "--self-contained-html",
        "-v",
        "--tb=short",
        "--json-report",
        f"--json-report-file={json_report}",
        "--timeout=30",
    ]
    if headed:
        cmd.append("--headed")

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

    data: dict = {}
    if json_report.exists():
        try:
            data = json.loads(json_report.read_text())
        except Exception:
            pass

    summary = data.get("summary", {})
    passed = summary.get("passed", 0)
    failed = summary.get("failed", 0)
    errors = summary.get("error", 0)
    skipped = summary.get("skipped", 0)
    total = summary.get("total", 0)

    output = {
        "return_code": result.returncode,
        "total": total,
        "passed": passed,
        "failed": failed + errors,
        "skipped": skipped,
        "duration": data.get("duration", 0),
        "tests": data.get("tests", []),
        "html_report": str(html_report),
        "json_report": str(json_report),
        "stdout": result.stdout[-4000:],
        "stderr": result.stderr[-1000:],
    }

    print(f"\n{'='*50}")
    print(f"Results: {passed}/{total} passed", end="")
    if failed:
        print(f"  |  {failed} FAILED", end="")
    if skipped:
        print(f"  |  {skipped} skipped", end="")
    print(f"\nDuration: {data.get('duration', 0):.1f}s")
    print(f"Report: {html_report}")
    print("=" * 50)

    return output


def _ensure_chromium() -> None:
    try:
        subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            capture_output=True,
            timeout=120,
        )
    except Exception:
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run pytest-playwright test suite")
    parser.add_argument("--tests-dir", required=True, help="Directory containing test files")
    parser.add_argument("--base-url", required=True, help="Base URL of the app under test")
    parser.add_argument("--headed", action="store_true", help="Run browser in headed mode")
    args = parser.parse_args()

    try:
        results = run_tests(args.tests_dir, args.base_url, args.headed)
        print(json.dumps(results, indent=2, default=str))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)
