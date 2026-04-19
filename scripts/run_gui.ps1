param(
    [string]$Python = ""
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (-not $Python) {
    if (Test-Path $venvPython) {
        $Python = $venvPython
    } else {
        $Python = "python"
    }
}

$env:PYTHONPATH = Join-Path $repoRoot "src"

Push-Location $repoRoot
try {
    & $Python -m topic_matcher_gui
} finally {
    Pop-Location
}
