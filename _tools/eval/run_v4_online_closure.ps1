<#
.SYNOPSIS
    RSI v4 online closure runner (d4-2 -> d2-2 check -> d3-1 smoke/full -> Carbon live sign-off verify).
.DESCRIPTION
    Avoids manual copy-pasting of commands. Requires a valid live model config JSON via -ModelsJson.
    Does not touch real_v3_*, swap_seeds.json, protected_tasks.json, canary_suite.json, or _tools/secret_guard.py.
#>
[CmdletBinding()]
param(
    [string]$ModelsJson = "D:\rsi_rt_v4\models_live.json",
    [string]$Model = "",
    [string]$ProposerModel = "",
    [string]$LiveOutDir = "D:\rsi_rt_v4\live",
    [string]$LiveSignoffJson = "D:\腾讯AI\skills\_tools\eval\carbon_signoff_v4_live.json",
    [int]$Workers = 4,
    [int]$TargetSeeds = 16,
    [switch]$SkipCalibration,
    [switch]$SmokeOnly,
    [switch]$SkipV2GateCheck,
    [switch]$VerifyLiveSignoff
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$RepoRoot = "D:\腾讯AI\skills"
$Py = Join-Path $RepoRoot "envs\default\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    throw "Python interpreter not found: $Py"
}

Set-Location $RepoRoot

Write-Host "[Step 0] Offline preflight: verify_suites_v4 + unit tests..." -ForegroundColor Cyan
& $Py _tools/eval/verify_suites_v4.py
if ($LASTEXITCODE -ne 0) { throw "verify_suites_v4.py failed ($LASTEXITCODE)" }

& $Py -m unittest -v _tools/eval/test_rsi_7pt_patches.py
if ($LASTEXITCODE -ne 0) { throw "test_rsi_7pt_patches.py failed ($LASTEXITCODE)" }

if (-not (Test-Path $ModelsJson)) {
    throw "Live models JSON not found: $ModelsJson. Create it or pass -ModelsJson <path> before running online closure."
}
$env:RSI_MODELS_JSON = $ModelsJson
Write-Host "[Env] RSI_MODELS_JSON = $env:RSI_MODELS_JSON" -ForegroundColor Green

New-Item -ItemType Directory -Force -Path $LiveOutDir | Out-Null
$LiveSeedsPath = Join-Path $LiveOutDir "swap_seeds_v4_live.json"

$ModelArgs = @()
if ($Model) { $ModelArgs += @("--model", $Model) }
$ProposerArgs = @()
if ($ProposerModel) { $ProposerArgs += @("--proposer-model", $ProposerModel) }

# Step 1: d4-2 online holdout calibration
if (-not $SkipCalibration) {
    Write-Host "[Step 1 / d4-2] Running swap_runner check-seeds against suites_v4..." -ForegroundColor Cyan
    & $Py _tools/eval/swap_runner.py check-seeds `
        --suites _tools/eval/suites_v4 `
        --out $LiveSeedsPath `
        --workers $Workers `
        @ModelArgs
    if ($LASTEXITCODE -ne 0) { throw "d4-2 check-seeds failed ($LASTEXITCODE)" }
} else {
    if (-not (Test-Path $LiveSeedsPath)) {
        $LiveSeedsPath = "_tools/eval/swap_seeds_v4.json"
    }
    Write-Host "[Step 1 / d4-2] Skipped calibration; using seeds: $LiveSeedsPath" -ForegroundColor Yellow
}

# Step 2: d2-2 verify v2_milestone_status().graduated == True & zero chain breaks
if (-not $SkipV2GateCheck) {
    Write-Host "[Step 2 / d2-2] Verifying v2_milestone_status()..." -ForegroundColor Cyan
    & $Py -c "import json, sys; sys.path.insert(0, '_tools/eval'); import rsi_eval as R; st = R.v2_milestone_status(); print(json.dumps(st, ensure_ascii=False, indent=2)); assert st.get('graduated') is True, 'V2 not graduated'; assert not st.get('chain_breaks'), f'chain breaks remain: {st.get(\"chain_breaks\")}'"
    if ($LASTEXITCODE -ne 0) { throw "d2-2 V2 graduation gate failed ($LASTEXITCODE)" }
} else {
    Write-Host "[Step 2 / d2-2] Skipped V2 graduation gate check by flag." -ForegroundColor Yellow
}

# Step 3a: d3-1 smoke run (--limit 3)
$SmokeDir = Join-Path $LiveOutDir "smoke"
New-Item -ItemType Directory -Force -Path $SmokeDir | Out-Null
Write-Host "[Step 3a / d3-1] Running 3-seed live smoke..." -ForegroundColor Cyan
& $Py _tools/eval/swap_runner.py run `
    --seeds $LiveSeedsPath `
    --ledger-dir (Join-Path $SmokeDir "ledger") `
    --runtime-dir (Join-Path $SmokeDir "rt") `
    --out (Join-Path $SmokeDir "swap_v4_smoke_report.md") `
    --limit 3 `
    --workers $Workers `
    @ModelArgs @ProposerArgs
if ($LASTEXITCODE -ne 0) { throw "d3-1 smoke run failed ($LASTEXITCODE)" }

if ($SmokeOnly) {
    Write-Host "[Done] SmokeOnly finished cleanly." -ForegroundColor Green
    exit 0
}

# Step 3b: d3-1 full 16-seed run
$FullDir = Join-Path $LiveOutDir "full"
New-Item -ItemType Directory -Force -Path $FullDir | Out-Null
Write-Host "[Step 3b / d3-1] Running full $TargetSeeds-seed live L3 swap..." -ForegroundColor Cyan
& $Py _tools/eval/swap_runner.py run `
    --seeds $LiveSeedsPath `
    --ledger-dir (Join-Path $FullDir "ledger") `
    --runtime-dir (Join-Path $FullDir "rt") `
    --out (Join-Path $FullDir "swap_v4_report_live.md") `
    --target $TargetSeeds `
    --workers $Workers `
    @ModelArgs @ProposerArgs
if ($LASTEXITCODE -ne 0) { throw "d3-1 full swap run failed ($LASTEXITCODE)" }

# Step 4: Verify Carbon online_release_audit PASS sign-off (optional flag)
if ($VerifyLiveSignoff) {
    if (-not (Test-Path $LiveSignoffJson)) {
        throw "Live Carbon sign-off JSON not found: $LiveSignoffJson"
    }
    Write-Host "[Step 4] Verifying Carbon live sign-off ($LiveSignoffJson)..." -ForegroundColor Cyan
    & $Py _tools/eval/verify_carbon_signoff.py $LiveSignoffJson
    if ($LASTEXITCODE -ne 0) { throw "Carbon live sign-off verification failed ($LASTEXITCODE)" }
}

Write-Host "[Done] RSI v4 online closure script completed." -ForegroundColor Green
