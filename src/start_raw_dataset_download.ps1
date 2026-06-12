$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$Downloader = Join-Path $PSScriptRoot "resumable_download.py"
$Output = Join-Path $ProjectRoot "data\raw\Battery_Dataset.zip"
$LogOut = Join-Path $ProjectRoot "logs\raw_dataset_download.out.log"
$LogErr = Join-Path $ProjectRoot "logs\raw_dataset_download.err.log"
$PidFile = Join-Path $ProjectRoot "logs\raw_dataset_download.pid"

$existingPid = $null
if (Test-Path $PidFile) {
    $recordedPid = Get-Content $PidFile -ErrorAction SilentlyContinue
    if ($recordedPid) {
        $existingProcess = Get-Process -Id $recordedPid -ErrorAction SilentlyContinue
        if ($existingProcess) {
            $existingPid = $existingProcess.Id
        }
    }
}

if (-not $existingPid) {
    try {
        $existing = Get-CimInstance Win32_Process -ErrorAction Stop | Where-Object {
            $_.ExecutablePath -eq $Python -and $_.CommandLine -like "*resumable_download.py*" -and $_.CommandLine -like "*Battery_Dataset.zip*"
        }
        if ($existing) {
            $existingPid = $existing[0].ProcessId
        }
    } catch {
        Write-Host "CIM process inspection unavailable; relying on the project PID file."
    }
}

if ($existingPid) {
    Write-Host "Download already running: $existingPid"
    exit 0
}

New-Item -ItemType Directory -Force -Path (Split-Path $Output), (Split-Path $LogOut) | Out-Null
$arguments = @(
    $Downloader,
    "--url", "https://zenodo.org/api/records/10963339/files/Battery%20Dataset.zip/content",
    "--out", $Output,
    "--md5", "a635cef9678e0de21f9d5c1f78a4342c",
    "--size", "2438769934",
    "--retries", "1000",
    "--timeout", "180"
)
$pathValue = $env:Path
[System.Environment]::SetEnvironmentVariable("PATH", $null, "Process")
[System.Environment]::SetEnvironmentVariable("Path", $pathValue, "Process")
$process = Start-Process -FilePath $Python -ArgumentList $arguments -WorkingDirectory $ProjectRoot -WindowStyle Hidden `
    -RedirectStandardOutput $LogOut -RedirectStandardError $LogErr -PassThru
$process.Id | Set-Content -Encoding ascii $PidFile
Write-Host "Started raw dataset download PID $($process.Id)"
