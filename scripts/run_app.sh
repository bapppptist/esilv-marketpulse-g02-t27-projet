#!/usr/bin/env bash
# Lance le dashboard. Usage : ./scripts/run_app.sh [sample|yahoo]
set -euo pipefail
SOURCE="${1:-sample}"
python -m src.app.dashboard --source "$SOURCE"
