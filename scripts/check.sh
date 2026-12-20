#!/usr/bin/env bash
# Lance les mêmes vérifications que la CI, en local.
set -euo pipefail
ruff check .
ruff format --check .
pytest -q
