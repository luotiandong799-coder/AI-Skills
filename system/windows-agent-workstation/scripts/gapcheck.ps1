<#
.SYNOPSIS
    Read-only gap check for a Windows AI Agent workstation.
.DESCRIPTION
    Complements ziqingziqing/better-ai-windows scripts/doctor.py.
    Checks the items upstream does not: execution policy, Win32 long paths, Developer Mode,
    Git core.longpaths / core.quotepath, WindowsApps python stub shadowing, WSL, Dev Drive
    (ReFS volume), PowerShell profile marker, SCOOP env, and the 13-item golden CLI list.
    Makes NO changes. Compatible with Windows PowerShell 5.1 and PowerShell 7.
.PARAMETER Json
    Print machine-readable JSON instead of a table.
.PARAMETER Strict
    Exit code 1 when any GAP or MISSING item exists.
#>
[CmdletBinding()]
param(
    [switch]$Json,
    [switch]$Strict
)

$ErrorActionPreference = 'SilentlyContinue'
$rows = @()

function Add-Row([string]$Check, [string]$Status, [string]$Detail) {
    $script:rows += [pscustomobject]@{ Check = $Check; Status = $Status; Detail = $Detail }
}

function Get-RegValue([string]$Path, [string]$Name) {
    try {
        return (Get-ItemProperty -LiteralPath $Path -Name $Name -ErrorAction Stop).$Name
    } catch {
        return $null
    }
}

# --- OS info ---------------------------------------------------------------
try {
    $os = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop
    $psv = $PSVersionTable.PSVersion.ToString()
    Add-Row 'host' 'INFO' ("Windows {0} (build {1}), PowerShell {2}" -f $os.Caption, $os.BuildNumber, $psv)
} catch {
    Add-Row 'host' 'INFO' ("PowerShell " + $PSVersionTable.PSVersion.ToString())
}

# --- Execution policy ------------------------------------------------------
# Read configured scopes only (ignore the per-process override set by -ExecutionPolicy Bypass).
$scopes = @{}
Get-ExecutionPolicy -List | ForEach-Object { $scopes[[string]$_.Scope] = [string]$_.ExecutionPolicy }
$configured = 'Restricted'
foreach ($sc in @('MachinePolicy', 'UserPolicy', 'CurrentUser', 'LocalMachine')) {
    if ($scopes.ContainsKey($sc) -and $scopes[$sc] -ne 'Undefined') { $configured = $scopes[$sc]; break }
}
if ($configured -eq 'Restricted' -or $configured -eq 'AllSigned') {
    Add-Row 'ExecutionPolicy' 'GAP' ("configured={0}; run: Set-ExecutionPolicy RemoteSigned -Scope CurrentUser" -f $configured)
} else {
    Add-Row 'ExecutionPolicy' 'OK' ("configured=" + $configured)
}

# --- System registry switches ---------------------------------------------
$lp = Get-RegValue 'HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem' 'LongPathsEnabled'
if ("$lp" -eq '1') { Add-Row 'LongPathsEnabled' 'OK' '1' }
else { Add-Row 'LongPathsEnabled' 'GAP' 'not 1; elevated script: run-admin-unlock.ps1 (module 03)' }

$devMode = Get-RegValue 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock' 'AllowDevelopmentWithoutDevLicense'
if ("$devMode" -eq '1') { Add-Row 'Developer Mode' 'OK' '1' }
else { Add-Row 'Developer Mode' 'GAP' 'not 1; elevated script: run-admin-unlock.ps1 (module 03)' }

# --- Git config ------------------------------------------------------------
$git = Get-Command git -ErrorAction SilentlyContinue | Select-Object -First 1
if ($git) {
    $glp = (& git config --global --get core.longpaths 2>$null | Out-String).Trim()
    if (-not $glp) { $glp = (& git config --system --get core.longpaths 2>$null | Out-String).Trim() }
    if ($glp -eq 'true') { Add-Row 'git core.longpaths' 'OK' 'true' }
    else { Add-Row 'git core.longpaths' 'GAP' 'run: git config --global core.longpaths true' }

    $gqp = (& git config --global --get core.quotepath 2>$null | Out-String).Trim()
    if ($gqp -eq 'false') { Add-Row 'git core.quotepath' 'OK' 'false' }
    else { Add-Row 'git core.quotepath' 'WARN' 'run: git config --global core.quotepath false (keeps CJK file names readable)' }
} else {
    Add-Row 'git' 'MISSING' 'git not on PATH'
}

# --- Python resolution (real interpreter vs WindowsApps stub) --------------
$pys = @(Get-Command python -All -ErrorAction SilentlyContinue)
if ($pys.Count -eq 0) {
    Add-Row 'python' 'GAP' 'no python on PATH; winget install --id Python.Python.3.12 --scope user'
} elseif ($pys[0].Source -match 'WindowsApps') {
    Add-Row 'python' 'GAP' ('first python is the Microsoft Store stub: ' + $pys[0].Source)
} else {
    Add-Row 'python' 'OK' $pys[0].Source
}

# --- WSL -------------------------------------------------------------------
$wsl = Get-Command wsl.exe -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $wsl) {
    Add-Row 'WSL' 'GAP' 'wsl.exe not found; elevated: wsl --install (WSL2 needed for Claude Code sandboxing)'
} else {
    & wsl.exe --status *> $null
    $code = $LASTEXITCODE
    if ($code -eq 0) {
        Add-Row 'WSL' 'OK' 'wsl --status exit 0 (do not print wsl text: UTF-16 output garbles in console)'
    } else {
        Add-Row 'WSL' 'WARN' 'wsl.exe present but wsl --status failed; install a distro: wsl --install -d Ubuntu'
    }
}

# --- Dev Drive (ReFS volume) ----------------------------------------------
$refs = @(Get-Volume -ErrorAction SilentlyContinue | Where-Object { $_.FileSystemType -eq 'ReFS' })
if ($refs.Count -gt 0) {
    $letters = ($refs | ForEach-Object { "$($_.DriveLetter):" }) -join ', '
    Add-Row 'Dev Drive (ReFS)' 'OK' ('ReFS volume: ' + $letters)
} else {
    $build = 0
    if ($os) { $build = [int]$os.BuildNumber }
    if ($build -ge 22621) {
        Add-Row 'Dev Drive (ReFS)' 'WARN' 'no ReFS volume; Win11 can create one (>=50GB free, Format-Volume -DevDrive)'
    } else {
        Add-Row 'Dev Drive (ReFS)' 'N/A' 'requires Windows 11 build 22621.2338+'
    }
}

# --- PowerShell profile marker (module 03) ---------------------------------
$docs = [Environment]::GetFolderPath('MyDocuments')
$profiles = @(
    (Join-Path $docs 'PowerShell\Microsoft.PowerShell_profile.ps1'),
    (Join-Path $docs 'WindowsPowerShell\Microsoft.PowerShell_profile.ps1')
)
foreach ($p in $profiles) {
    if (-not (Test-Path -LiteralPath $p)) {
        Add-Row 'ps profile' 'WARN' ('missing: ' + $p)
    } elseif (Select-String -LiteralPath $p -Pattern 'better-ai-windows' -Quiet) {
        Add-Row 'ps profile' 'OK' ('marker found: ' + $p)
    } else {
        Add-Row 'ps profile' 'WARN' ('no better-ai-windows marker: ' + $p)
    }
}

# --- Scoop env -------------------------------------------------------------
$scoopUser = [Environment]::GetEnvironmentVariable('SCOOP', 'User')
if ($scoopUser) { Add-Row 'SCOOP env' 'OK' $scoopUser }
else { Add-Row 'SCOOP env' 'WARN' 'user env SCOOP not set (module 01 sets it)' }

# --- Golden CLI presence (same 13 names as upstream doctor) ----------------
$clis = @('scoop', 'es', 'rg', 'fd', 'jq', 'fzf', 'bat', '7z', 'uv', 'gh', 'pwsh', 'git', 'zone')
foreach ($c in $clis) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { Add-Row ('cli ' + $c) 'OK' $cmd.Source }
    else { Add-Row ('cli ' + $c) 'MISSING' 'not on PATH' }
}

# --- Output ----------------------------------------------------------------
if ($Json) {
    $rows | ConvertTo-Json -Depth 3
    return
}

$rows | Format-Table -AutoSize | Out-String -Width 220 | Write-Output
$gapCount = @($rows | Where-Object { $_.Status -eq 'GAP' }).Count
$missCount = @($rows | Where-Object { $_.Status -eq 'MISSING' }).Count
$warnCount = @($rows | Where-Object { $_.Status -eq 'WARN' }).Count
Write-Output ("Summary: GAP={0} MISSING={1} WARN={2} TOTAL={3}" -f $gapCount, $missCount, $warnCount, $rows.Count)

if ($Strict -and ($gapCount + $missCount) -gt 0) { exit 1 }