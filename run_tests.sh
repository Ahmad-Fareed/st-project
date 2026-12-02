#!/usr/bin/env bash
# macOS / Linux helper.  Examples:
#   ./run_tests.sh                    whole suite, chromium, headless
#   ./run_tests.sh -m Smoke           only @Smoke scenarios
#   ./run_tests.sh --browser webkit   another browser
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "[setup] Creating virtual environment..."
  python3 -m venv .venv
  .venv/bin/pip install --upgrade pip
  .venv/bin/pip install -r requirements.txt
  .venv/bin/python -m playwright install chromium firefox webkit
fi

set +e
.venv/bin/python -m pytest "$@"
result=$?
set -e

if command -v allure >/dev/null 2>&1; then
  allure serve allure-results
else
  echo "Allure CLI not found. View the report with:  npx allure-commandline serve allure-results"
fi
exit $result
