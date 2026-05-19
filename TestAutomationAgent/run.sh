#!/usr/bin/env bash
# Run the UI test automation agent autonomously (no interruption).
# Usage: ./run.sh
#        ./run.sh path/to/config.md   (optional: use a different config file)

set -euo pipefail

CONFIG="${1:-config.md}"

if [[ ! -f "$CONFIG" ]]; then
  echo "Error: config file '$CONFIG' not found."
  echo "Edit config.md with your app_url and source_dir, then re-run."
  exit 1
fi

echo "UI Test Automation Agent"
echo "Config: $CONFIG"
echo "========================================"

claude -p "Read ${CONFIG} and execute the full UI test automation workflow described in CLAUDE.md. \
Work completely autonomously — do not stop or ask for input. \
Generate all test files, run the tests, and produce the HTML report."
