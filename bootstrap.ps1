param(
  [switch]$Docker
)
if ($Docker) {
  Write-Host "Starting with Docker..."
  docker compose up --build
  exit $LASTEXITCODE
}

Write-Host "Bootstrapping local Python env..."
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  Write-Error "Python not found. Install Python 3.11+ and re-run."
  exit 1
}
python -m venv backend/.venv
. backend/.venv/Scripts/Activate.ps1
pip install -r backend/requirements.txt
if (-not (Test-Path backend/.env)) { Copy-Item backend/.env.example backend/.env }
$env:DATABASE_URL = (Get-Content backend/.env | Where-Object { $_ -match '^DATABASE_URL=' } | ForEach-Object { $_.Split('=')[1] })
python - << 'PY'
from app.models import Base
from sqlalchemy import create_engine
import os
url = os.getenv('DATABASE_URL','postgresql+psycopg2://postgres:postgres@localhost:5432/analytics')
engine = create_engine(url)
Base.metadata.create_all(engine)
print('DB initialized')
PY
python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
