#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -d .venv ]] || python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip wheel >/dev/null
pip install -r requirements.txt
echo "OK — attiva con: source .venv/bin/activate"
