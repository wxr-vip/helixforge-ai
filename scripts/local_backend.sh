#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../backend"
python -m app.db.init_db
uvicorn app.main:app --reload --port 8000
