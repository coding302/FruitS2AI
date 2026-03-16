# Quick check: Upload API and (optional) BFF
# Run from project root: .\scripts\check_services.ps1

$UploadUrl = "http://127.0.0.1:8502/health"
$BffUrl    = "http://127.0.0.1:8000/health"

Write-Host "Checking services..." -ForegroundColor Cyan
Write-Host ""

# Upload API (fruit)
try {
    $r = Invoke-RestMethod -Uri $UploadUrl -TimeoutSec 3 -ErrorAction Stop
    if ($r.status -eq "ok") {
        Write-Host "[OK] Upload API (8502): $($r.service)" -ForegroundColor Green
    } else {
        Write-Host "[?] Upload API responded: $r" -ForegroundColor Yellow
    }
} catch {
    Write-Host "[--] Upload API (8502): not running. Start with: cd fruit; uvicorn api_upload:app --host 127.0.0.1 --port 8502" -ForegroundColor Gray
}

# BFF
try {
    $r = Invoke-RestMethod -Uri $BffUrl -TimeoutSec 3 -ErrorAction Stop
    if ($r.status -eq "ok") {
        Write-Host "[OK] BFF (8000): running" -ForegroundColor Green
    } else {
        Write-Host "[?] BFF responded: $r" -ForegroundColor Yellow
    }
} catch {
    Write-Host "[--] BFF (8000): not running (optional for HTML prototypes)" -ForegroundColor Gray
}

Write-Host ""
Write-Host "See TEST_APP.md for full test steps." -ForegroundColor Cyan
