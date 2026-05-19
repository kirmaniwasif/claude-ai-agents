#!/usr/bin/env python3
"""
Tool: Generate a standalone HTML dashboard report from pytest JSON results.

Usage:
    python tools/generate_report.py --results reports/results.json
    python tools/generate_report.py --results reports/results.json --output reports/test_report.html
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


def generate_report(results_path: str, output_path: str = "reports/test_report.html") -> str:
    results_file = Path(results_path)
    if not results_file.exists():
        raise FileNotFoundError(f"Results file not found: {results_path}")

    data = json.loads(results_file.read_text())

    summary = data.get("summary", {})
    passed = summary.get("passed", 0)
    failed = summary.get("failed", 0) + summary.get("error", 0)
    skipped = summary.get("skipped", 0)
    total = summary.get("total", 0)
    duration = data.get("duration", 0)
    pass_rate = (passed / total * 100) if total > 0 else 0

    status_color = "#28a745" if failed == 0 else "#dc3545"
    overall_label = "PASSED" if failed == 0 else "FAILED"

    test_rows = _build_test_rows(data.get("tests", []))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>UI Test Report</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@4.6.2/dist/css/bootstrap.min.css">
  <style>
    body {{ background:#f8f9fa; font-family:Arial,sans-serif; padding:30px; }}
    .stat {{ font-size:2.2rem; font-weight:700; }}
    .border-status {{ border-left:6px solid {status_color}; }}
    pre {{ white-space:pre-wrap; word-break:break-word; font-size:0.78rem; }}
  </style>
</head>
<body>
<div class="container-fluid">
  <div class="d-flex align-items-center mb-4">
    <h1 class="mr-3 mb-0">UI Automation Test Report</h1>
    <span class="badge badge-{'success' if failed==0 else 'danger'} p-2" style="font-size:1rem">{overall_label}</span>
  </div>
  <p class="text-muted">Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>

  <div class="row mb-4">
    <div class="col-md-3">
      <div class="card border-status">
        <div class="card-body text-center">
          <div class="stat">{total}</div>
          <div class="text-muted">Total Tests</div>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card">
        <div class="card-body text-center">
          <div class="stat text-success">{passed}</div>
          <div class="text-muted">Passed</div>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card">
        <div class="card-body text-center">
          <div class="stat text-danger">{failed}</div>
          <div class="text-muted">Failed</div>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card">
        <div class="card-body text-center">
          <div class="stat text-warning">{skipped}</div>
          <div class="text-muted">Skipped</div>
        </div>
      </div>
    </div>
  </div>

  <div class="row mb-4">
    <div class="col-md-8">
      <div class="card">
        <div class="card-body">
          <h5 class="card-title">Pass Rate — {pass_rate:.1f}%</h5>
          <div class="progress" style="height:22px">
            <div class="progress-bar bg-success" style="width:{pass_rate:.1f}%">{pass_rate:.1f}%</div>
            <div class="progress-bar bg-danger" style="width:{100-pass_rate:.1f}%"></div>
          </div>
        </div>
      </div>
    </div>
    <div class="col-md-4">
      <div class="card">
        <div class="card-body text-center">
          <h5 class="card-title">Duration</h5>
          <div class="stat">{duration:.1f}<small style="font-size:1rem">s</small></div>
        </div>
      </div>
    </div>
  </div>

  <div class="card">
    <div class="card-header"><h5 class="mb-0">Test Results</h5></div>
    <div class="card-body p-0">
      <table class="table table-sm mb-0 table-hover">
        <thead class="thead-dark">
          <tr>
            <th style="width:50%">Test</th>
            <th style="width:10%">Status</th>
            <th style="width:10%">Duration</th>
            <th>Details</th>
          </tr>
        </thead>
        <tbody>
          {test_rows}
        </tbody>
      </table>
    </div>
  </div>
</div>
</body>
</html>"""

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return str(out)


def _build_test_rows(tests: list) -> str:
    if not tests:
        return '<tr><td colspan="4" class="text-center text-muted p-3">No test details available</td></tr>'

    rows = []
    outcome_classes = {
        "passed": "table-success",
        "failed": "table-danger",
        "error": "table-danger",
        "skipped": "table-warning",
    }
    badge_colors = {
        "passed": "success",
        "failed": "danger",
        "error": "danger",
        "skipped": "warning",
    }

    for test in tests:
        outcome = test.get("outcome", "unknown")
        node_id = test.get("nodeid", "")
        dur = test.get("duration", 0) or 0
        row_class = outcome_classes.get(outcome, "")

        longrepr = ""
        call = test.get("call", {}) or {}
        if call.get("longrepr"):
            longrepr = str(call["longrepr"])[:400]

        rows.append(f"""
        <tr class="{row_class}">
          <td><code style="font-size:0.8rem">{node_id}</code></td>
          <td><span class="badge badge-{badge_colors.get(outcome,'secondary')}">{outcome.upper()}</span></td>
          <td>{dur:.2f}s</td>
          <td><small><pre class="mb-0">{longrepr}</pre></small></td>
        </tr>""")

    return "".join(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate HTML test report from pytest JSON results")
    parser.add_argument("--results", required=True, help="Path to results.json")
    parser.add_argument("--output", default="reports/test_report.html", help="Output HTML path")
    args = parser.parse_args()

    try:
        out_path = generate_report(args.results, args.output)
        print(f"Report generated: {out_path}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
