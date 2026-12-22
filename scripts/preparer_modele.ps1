$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
Set-Location $repo
$python = Join-Path $repo '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Creer .venv et installer requirements.txt avant cette etape.' }
New-Item -ItemType Directory -Force data, models, reports | Out-Null
& $python donnees.py
if ($LASTEXITCODE -ne 0) { throw 'Generation des donnees en echec.' }
foreach ($script in @('src/preparer.py','src/entrainer.py','src/evaluer.py')) {
    & $python $script
    if ($LASTEXITCODE -ne 0) { throw "Echec de $script" }
}
foreach ($destination in @('fraude-api/models','tp10-api/models','tp11-projet/api/models')) {
    New-Item -ItemType Directory -Path $destination -Force | Out-Null
    Copy-Item -LiteralPath models/model.pkl -Destination $destination
}
Write-Host 'Donnees et modele regeneres localement. Ils restent exclus de Git.'
