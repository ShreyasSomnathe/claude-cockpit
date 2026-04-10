# curl-install for claude-cockpit (Windows).
# Downloads the latest release .pyz and drops it in %USERPROFILE%\.local\bin\
$ErrorActionPreference = "Stop"

$repo = "ShreyasSomnathe/claude-cockpit"
$dest = Join-Path $env:USERPROFILE ".local\bin"
New-Item -ItemType Directory -Force -Path $dest | Out-Null

$release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/latest"
$asset = $release.assets | Where-Object { $_.name -eq "claude-cockpit.pyz" } | Select-Object -First 1

if (-not $asset) {
    Write-Error "No release asset found. Try: pipx install git+https://github.com/$repo"
    exit 1
}

$pyzPath = Join-Path $dest "claude-cockpit.pyz"
Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $pyzPath

# Shim so `claude-cockpit` works in cmd/powershell
$shim = Join-Path $dest "claude-cockpit.cmd"
"@echo off`r`npython `"$pyzPath`" %*" | Out-File -FilePath $shim -Encoding ascii

Write-Host "Installed: $pyzPath"
Write-Host "Shim:      $shim"
Write-Host "Add $dest to PATH if it isn't already."
