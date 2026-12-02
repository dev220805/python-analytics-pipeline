param(
  [string]$EnvFile = ".env"
)
if (Test-Path $EnvFile) {
  Get-Content $EnvFile | ForEach-Object {
    if ($_ -match '^(.*?)=(.*)$') {
      $name=$Matches[1]; $value=$Matches[2]
      [System.Environment]::SetEnvironmentVariable($name, $value)
    }
  }
}
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
