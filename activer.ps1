Set-Location $PSScriptRoot
if (!(Test-Path .venv/Scripts/Activate.ps1)) { throw 'Creer .venv avec preparer_environnement.ps1' }
. ./.venv/Scripts/Activate.ps1
$env:MLFLOW_TRACKING_URI = 'sqlite:///mlflow.db'
$env:DVC_SITE_CACHE_DIR = "$PSScriptRoot/.dvc-site-cache"
$env:MPLBACKEND = 'Agg'
$env:MLFLOW_DISABLE_AGENT_HINT = '1'
Write-Host 'Environnement commun TP01-TP04 actif.'
