param(
    [string]$BasePython = "D:\Environments\Anaconda\envs\ZhiYan\python.exe"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VirtualEnvironment = Join-Path $ProjectRoot ".venv"
$VirtualPython = Join-Path $VirtualEnvironment "Scripts\python.exe"

if (-not (Test-Path -LiteralPath $BasePython)) {
    throw "Python interpreter not found: $BasePython"
}

if (-not (Test-Path -LiteralPath $VirtualPython)) {
    & $BasePython -m venv $VirtualEnvironment --system-site-packages
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to create the project virtual environment."
    }
}

& $VirtualPython -m pip install -e "$ProjectRoot[dev]"
if ($LASTEXITCODE -ne 0) {
    throw "Failed to install project dependencies."
}
