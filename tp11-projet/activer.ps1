$flutterBin = Join-Path $PSScriptRoot '..\.tools\flutter\bin'
if (Test-Path (Join-Path $flutterBin 'flutter.bat')) {
    $env:Path = "$flutterBin;$env:Path"
} elseif (-not (Get-Command flutter.bat -ErrorAction SilentlyContinue)) {
    Write-Warning 'Installer Flutter et ajouter son dossier bin au PATH pour le parcours Flutter.'
}
$androidSdk = Join-Path $PSScriptRoot '..\.tools\android-sdk'
if (Test-Path (Join-Path $androidSdk 'cmdline-tools\latest\bin\sdkmanager.bat')) {
    $env:ANDROID_HOME = (Resolve-Path $androidSdk).Path
    $env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
    $env:Path = "$env:ANDROID_HOME\platform-tools;$env:ANDROID_HOME\cmdline-tools\latest\bin;$env:Path"
}
Write-Host 'Configuration TP11 chargee. Projets : app_fraude et app_mobile.'
