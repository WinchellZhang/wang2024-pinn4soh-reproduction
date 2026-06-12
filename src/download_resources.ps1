param(
    [switch]$DownloadLargeDataset
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PaperDir = Join-Path $ProjectRoot "papers"
$ExternalDir = Join-Path $ProjectRoot "external"
$RawDataDir = Join-Path $ProjectRoot "data\raw"

New-Item -ItemType Directory -Force -Path $PaperDir, $ExternalDir, $RawDataDir | Out-Null

function Invoke-ResumableDownload {
    param(
        [string]$Url,
        [string]$OutFile,
        [string]$Md5 = "",
        [long]$Size = 0
    )

    $args = @(
        (Join-Path $PSScriptRoot "resumable_download.py"),
        "--url", $Url,
        "--out", $OutFile,
        "--retries", "50",
        "--timeout", "120"
    )
    if ($Md5) {
        $args += @("--md5", $Md5)
    }
    if ($Size -gt 0) {
        $args += @("--size", "$Size")
    }

    python @args
    if ($LASTEXITCODE -ne 0) {
        throw "Download failed with exit code ${LASTEXITCODE}: $OutFile"
    }
}

$paperUrl = "https://www.nature.com/articles/s41467-024-48779-z.pdf"
$paperOut = Join-Path $PaperDir "Wang_2024_PINN4SOH_Nature_Communications.pdf"
if (-not (Test-Path $paperOut)) {
    Invoke-ResumableDownload -Url $paperUrl -OutFile $paperOut
}

$codeZipUrl = "https://zenodo.org/api/records/11046967/files/wang-fujin/PINN4SOH-v1.zip/content"
$codeZipOut = Join-Path $ExternalDir "PINN4SOH-v1.zip"
Invoke-ResumableDownload -Url $codeZipUrl -OutFile $codeZipOut -Md5 "3ada7988d92d79ed187126bba375c09b" -Size 107295050

if ($DownloadLargeDataset) {
    $datasetUrl = "https://zenodo.org/api/records/10963339/files/Battery%20Dataset.zip/content"
    $datasetOut = Join-Path $RawDataDir "Battery Dataset.zip"
    Invoke-ResumableDownload -Url $datasetUrl -OutFile $datasetOut -Md5 "a635cef9678e0de21f9d5c1f78a4342c" -Size 2438769934
}

Write-Host "Resources downloaded under $ProjectRoot"
