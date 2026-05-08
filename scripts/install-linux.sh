#!/usr/bin/env bash
set -euo pipefail
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e '.[dev]'
mkdir -p output/{requirements,frontend,backend,database,delivery} storage/uploads
cp .env.example .env 2>/dev/null || true
echo "Run: uvicorn app.main:app --reload"
