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

Push-Location $repoRoot
try {
    & $Python -m pip install -r requirements-build.txt
    $env:PYTHONPATH = Join-Path $repoRoot "src"
    & $Python -m PyInstaller \
        --noconfirm \
        --clean \
        --windowed \
        --name "NewsTopicMatcherGUI" \
        --paths "src" \
        --collect-all sentence_transformers \
        --collect-all transformers \
        --collect-all tokenizers \
        --collect-all safetensors \
        src/topic_matcher_gui/__main__.py

    Write-Host "Build finished. Copy the local models folder next to dist/NewsTopicMatcherGUI/NewsTopicMatcherGUI.exe before running it."
} finally {
    Pop-Location
}
