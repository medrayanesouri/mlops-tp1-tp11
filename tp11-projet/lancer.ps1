param(
    [ValidateSet('API', 'Flask', 'FlaskV1', 'Django', 'Expo', 'Flutter', 'Muet')]
    [string]$Application = 'API'
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'activer.ps1')
$python = Join-Path $PSScriptRoot '..\.venv\Scripts\python.exe'
Set-Location $PSScriptRoot
switch ($Application) {
    'API' { Set-Location api; & $python -m uvicorn api.main:app --host 127.0.0.1 --port 8001 --env-file .env }
    'Flask' { & $python -m flask --app web_flask/app run --port 5002 }
    'FlaskV1' { & $python -m flask --app web_flask/app_v1 run --port 5001 }
    'Django' { Set-Location web_django; & $python manage.py runserver 8083 }
    'Expo' { Set-Location app_mobile; npx.cmd expo start --web --port 8081 }
    'Flutter' { Set-Location app_fraude; flutter.bat run -d chrome --web-port 8082 }
    'Muet' { & $python muet.py }
}
