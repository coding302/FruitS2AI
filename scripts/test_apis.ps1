# Test des APIs BFF (8000) et API Upload (8502)
# Usage: .\scripts\test_apis.ps1

$BFF = "http://127.0.0.1:8000"
$API = "http://127.0.0.1:8502"

function Test-Endpoint {
    param($Name, $Url)
    try {
        $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5
        Write-Host "[OK] $Name -> $($r.StatusCode)" -ForegroundColor Green
        if ($r.Content.Length -lt 500) { Write-Host "    $($r.Content)" }
        return $true
    } catch {
        Write-Host "[FAIL] $Name -> $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

Write-Host "`n=== Test des APIs ===" -ForegroundColor Cyan
Write-Host "BFF: $BFF  |  API Upload: $API`n"

Test-Endpoint "BFF /health" "$BFF/health"
Test-Endpoint "API Upload /health" "$API/health"
Test-Endpoint "BFF /api/bff/reference/stores" "$BFF/api/bff/reference/stores"
Test-Endpoint "BFF /api/bff/reference/regions" "$BFF/api/bff/reference/regions"
Test-Endpoint "BFF /api/bff/reference/sections" "$BFF/api/bff/reference/sections"
Test-Endpoint "BFF /api/bff/last-analysis" "$BFF/api/bff/last-analysis"
Test-Endpoint "API Upload /last-analysis" "$API/last-analysis"

Write-Host "`n=== Fin des tests ===" -ForegroundColor Cyan
