$ErrorActionPreference = "Stop"
py -3.12 -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
New-Item -ItemType Directory -Force -Path output\requirements, output\frontend, output\backend, output\database, output\delivery, storage\uploads | Out-Null
Write-Host "Run: uvicorn app.main:app --reload"
