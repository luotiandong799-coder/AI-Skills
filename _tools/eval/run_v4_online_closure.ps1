<#
.SYNOPSIS
    RSI v4b online closure runner (d4-2 -> d2-2 check -> d3-1 smoke/full -> Carbon live sign-off verify).
.DESCRIPTION
    Active benchmark mainline is real_v4b (swap_seeds_v4b.json) guarded by
    verify_suites_v4b.py --require-independent-review (hard-blocked until 480/480 signed).
    Preserves suites_v4 as read-only audit snapshot; synthetic suites_v5 is deprecated.
    Uses $PSScriptRoot to resolve repository root dynamically (zero hardcoded user paths).
#>
[CmdletBinding()]
param(
    [string]$ModelsJson = "D:\rsi_rt_v4\models_live.json",
    [string]$Model = "",
    [string]$ProposerModel = "",
    [string]$LiveOutDir = "D:\rsi_rt_v4\live",
    [string]$SeedsIn = "",
    [string]$SnapshotSuitesDir = "",
    [string]$LiveSignoffJson = "",
    [int]$Workers = 4,
    [int]$TargetSeeds = 16,
    [switch]$SkipCalibration,
    [switch]$SmokeOnly,
    [switch]$SkipV2GateCheck,
    [switch]$VerifyLiveSignoff
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$EvalDir = $PSScriptRoot
$RepoRoot = (Resolve-Path (Join-Path $EvalDir "..\..")).Path
$Py = Join-Path $RepoRoot "envs\default\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    throw "Python interpreter not found: $Py"
}

if (-not $SeedsIn) { $SeedsIn = Join-Path $EvalDir "swap_seeds_v4b.json" }
if (-not $SnapshotSuitesDir) { $SnapshotSuitesDir = Join-Path $EvalDir "suites_v4" }
if (-not $LiveSignoffJson) { $LiveSignoffJson = Join-Path $EvalDir "carbon_signoff_v4_live.json" }

Set-Location $RepoRoot

Write-Host "[Step 0] Offline preflight: suites_v4 snapshot check + verify_suites_v4b --require-independent-review + unit tests..." -ForegroundColor Cyan
if (-not (Test-Path $SnapshotSuitesDir)) {
    throw "Snapshot suites directory not found: $SnapshotSuitesDir"
}
Write-Host "[Snapshot] Preserved read-only audit snapshot: $SnapshotSuitesDir" -ForegroundColor DarkGray

$V4bVerifier = Join-Path $EvalDir "verify_suites_v4b.py"
if (-not (Test-Path $V4bVerifier)) {
    throw "Active v4b verifier missing: $V4bVerifier"
}
& $Py $V4bVerifier --require-independent-review
if ($LASTEXITCODE -ne 0) {
    throw "verify_suites_v4b.py --require-independent-review blocked/failed ($LASTEXITCODE). Complete 480/480 independent review before online closure."
}

& $Py -m unittest -v _tools/eval/test_rsi_7pt_patches.py
if ($LASTEXITCODE -ne 0) { throw "test_rsi_7pt_patches.py failed ($LASTEXITCODE)" }

if (-not (Test-Path $ModelsJson)) {
    throw "Live models JSON not found: $ModelsJson. Create it or pass -ModelsJson <path> before running online closure."
}
$env:RSI_MODELS_JSON = $ModelsJson
Write-Host "[Env] RSI_MODELS_JSON = $env:RSI_MODELS_JSON" -ForegroundColor Green

New-Item -ItemType Directory -Force -Path $LiveOutDir | Out-Null
$LiveSeedsPath = Join-Path $LiveOutDir "swap_seeds_v4b_live.json"
$SharedRuntimeDir = Join-Path $LiveOutDir "rt"
$SharedBcDir = Join-Path $SharedRuntimeDir "bc"
New-Item -ItemType Directory -Force -Path $SharedBcDir | Out-Null

$ModelArgs = @()
if ($Model) { $ModelArgs += @("--model", $Model) }
$ProposerArgs = @()
if ($ProposerModel) { $ProposerArgs += @("--proposer-model", $ProposerModel) }

# Step 1: d4-2 online holdout calibration (writes qualified seeds + pre-warms shared rt/bc cache)
if (-not $SkipCalibration) {
    Write-Host "[Step 1 / d4-2] Running calibrate_v4_holdout.py --online-execute on $SeedsIn..." -ForegroundColor Cyan
    & $Py _tools/eval/calibrate_v4_holdout.py `
        --online-execute `
        --seeds-in $SeedsIn `
        --out $LiveSeedsPath `
        --baseline-cache-dir $SharedBcDir `
        --target $TargetSeeds `
        --workers $Workers `
        @ModelArgs
    if ($LASTEXITCODE -ne 0) { throw "d4-2 calibrate_v4_holdout.py failed ($LASTEXITCODE)" }
} else {
    if (-not (Test-Path $LiveSeedsPath)) {
        $LiveSeedsPath = $SeedsIn
    }
    Write-Host "[Step 1 / d4-2] Skipped calibration; using seeds: $LiveSeedsPath" -ForegroundColor Yellow
}

# Step 2: d2-2 verify active independent_pass_chain (>=3 zero-human-edit entries, graduated == True)
if (-not $SkipV2GateCheck) {
    Write-Host "[Step 2 / d2-2] Verifying v2_milestone_status() active graduation chain..." -ForegroundColor Cyan
    & $Py -c "import json, sys; sys.path.insert(0, '_tools/eval'); import rsi_eval as R; st = R.v2_milestone_status(); print(json.dumps(st, ensure_ascii=False, indent=2)); chain = list(st.get('independent_pass_chain') or []); assert st.get('graduated') is True, 'V2 not graduated'; assert len(chain) >= 3, f'active independent_pass_chain < 3 ({len(chain)})'; assert all(not x.get('human_revision') for x in chain[-3:]), 'active chain contains human_revision'"
    if ($LASTEXITCODE -ne 0) { throw "d2-2 V2 graduation gate failed ($LASTEXITCODE)" }
} else {
    Write-Host "[Step 2 / d2-2] Skipped V2 graduation gate check by flag." -ForegroundColor Yellow
}

# Step 3a: d3-1 smoke run (--limit 3, shares ledger & runtime-dir so full run resumes cleanly)
$FullLedgerDir = Join-Path $LiveOutDir "ledger"
New-Item -ItemType Directory -Force -Path $FullLedgerDir | Out-Null
Write-Host "[Step 3a / d3-1] Running 3-seed live smoke..." -ForegroundColor Cyan
& $Py _tools/eval/swap_runner.py run `
    --seeds $LiveSeedsPath `
    --ledger-dir $FullLedgerDir `
    --runtime-dir $SharedRuntimeDir `
    --out (Join-Path $LiveOutDir "swap_v4b_smoke_report.md") `
    --limit 3 `
    --workers $Workers `
    @ModelArgs @ProposerArgs
if ($LASTEXITCODE -ne 0) { throw "d3-1 smoke run failed ($LASTEXITCODE)" }

if ($SmokeOnly) {
    Write-Host "[Done] SmokeOnly finished cleanly (3 seeds cached in $FullLedgerDir for resume)." -ForegroundColor Green
    exit 0
}

# Step 3b: d3-1 full 16-seed run (automatically resumes from the 3 smoke seeds + shared bc cache)
Write-Host "[Step 3b / d3-1] Running full $TargetSeeds-seed live L3 swap (resuming)..." -ForegroundColor Cyan
& $Py _tools/eval/swap_runner.py run `
    --seeds $LiveSeedsPath `
    --ledger-dir $FullLedgerDir `
    --runtime-dir $SharedRuntimeDir `
    --out (Join-Path $LiveOutDir "swap_v4b_report_live.md") `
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

Write-Host "[Done] RSI v4b online closure script completed." -ForegroundColor Green
