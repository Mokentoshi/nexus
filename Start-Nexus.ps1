$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Join-Path $PWD '.venv/Scripts/python.exe'
if (!(Test-Path $python)) {python -m venv .venv}
if (!(Test-Path .venv/Scripts/uvicorn.exe)) {
    & $python -m pip install -r requirements.txt
    if ($LASTEXITCODE) {throw 'pip failed'}
    & $python -m playwright install chromium --only-shell
    if ($LASTEXITCODE) {throw 'Chromium installation failed'}
}
if (!(Test-Path apps/web/out/index.html)) {
    Push-Location apps/web
    try {
        npm.cmd ci
        if ($LASTEXITCODE) {throw 'npm ci failed'}
        npm.cmd run build
        if ($LASTEXITCODE) {throw 'Next.js build failed'}
    } finally {Pop-Location}
}
if (!$env:OLLAMA_MODEL -and (Test-Path .tools/model)) {$env:OLLAMA_MODEL=Get-Content .tools/model}
if (!(Test-Path nexus.db) -or $env:DATABASE_URL) {
    & $python -m alembic upgrade head
    if ($LASTEXITCODE) {throw 'Migration failed'}
}
& $python -m uvicorn apps.api:app --port 8765
