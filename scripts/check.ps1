$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VirtualPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$FallbackPython = "D:\Environments\Anaconda\envs\ZhiYan\python.exe"
$Python = if (Test-Path -LiteralPath $VirtualPython) { $VirtualPython } else { $FallbackPython }
$Artifacts = Join-Path $ProjectRoot ".artifacts\dist"

function Invoke-ProjectPython {
    param([string[]]$Arguments)

    & $Python @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed: $Python $($Arguments -join ' ')"
    }
}

Set-Location $ProjectRoot
Invoke-ProjectPython -Arguments @("-m", "ruff", "format", "--check", ".")
Invoke-ProjectPython -Arguments @("-m", "ruff", "check", ".")
Invoke-ProjectPython -Arguments @("-m", "mypy", "src")
Invoke-ProjectPython -Arguments @("-m", "pytest")
New-Item -ItemType Directory -Force -Path $Artifacts | Out-Null
Invoke-ProjectPython -Arguments @(
    "-m", "pip", "wheel", ".", "--no-deps", "--wheel-dir", $Artifacts
)
