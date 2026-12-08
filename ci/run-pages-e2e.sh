#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export IW_CI_PROVIDER="${IW_CI_PROVIDER:-ci-cero-external}"
export CHROMIUM_PATH="${CHROMIUM_PATH:-$(python -c 'from playwright.sync_api import sync_playwright; p=sync_playwright().start(); print(p.chromium.executable_path); p.stop()')}"
python tests/pages_e2e.py
