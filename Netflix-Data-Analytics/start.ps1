param(
    [switch]$Test,
    [switch]$Notebook,
    [switch]$BuildOnly,
    [switch]$SkipInstall
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Invoke-Checked {
    param([string]$Exe, [string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Command failed with exit code $LASTEXITCODE" }
}
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Invoke-Checked -Exe "python" -Arguments @("-m","venv",".venv")
}
$Python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not $SkipInstall) {
    Invoke-Checked -Exe $Python -Arguments @("-m","pip","install","-r","requirements.txt")
}
if ($Test) {
    Invoke-Checked -Exe $Python -Arguments @("-m","pytest","tests","-v")
    exit 0
}
if ($Notebook) {
    Invoke-Checked -Exe $Python -Arguments @("-m","notebook")
    exit 0
}
if (Test-Path "data\raw\netflix_titles.csv") {
    Invoke-Checked -Exe $Python -Arguments @("-m","src.pipeline")
} elseif ($BuildOnly) {
    throw "Download netflix_titles.csv from Kaggle into data\raw."
} else {
    Write-Host "No local CSV: dashboard will let you upload the dataset."
}
if (-not $BuildOnly) {
    Invoke-Checked -Exe $Python -Arguments @("-m","streamlit","run","dashboard/app.py")
}
