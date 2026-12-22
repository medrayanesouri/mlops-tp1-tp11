# Dot-source this file in every TP07 PowerShell terminal.
. "$PSScriptRoot\activer.ps1"
$env:PREFECT_HOME = "$PSScriptRoot\.prefect-tp7"
$env:PREFECT_API_URL = 'http://127.0.0.1:4200/api'
$env:PREFECT_SERVER_ANALYTICS_ENABLED = 'false'
$env:PREFECT_SERVER_ALLOW_EPHEMERAL_MODE = 'false'
$env:PYTHONIOENCODING = 'utf-8'
$env:MLFLOW_DISABLE_AGENT_HINT = '1'
$env:MLFLOW_TRACKING_URI = 'http://127.0.0.1:5000'
$env:PATH = "$PSScriptRoot\.venv\Scripts;$env:PATH"
