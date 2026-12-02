$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VirtualPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$FallbackPython = "D:\Environments\Anaconda\envs\ZhiYan\python.exe"
$Python = if (Test-Path -LiteralPath $VirtualPython) { $VirtualPython } else { $FallbackPython }

& $Python -m uvicorn zhiyan.main:app --reload --host 127.0.0.1 --port 8000
