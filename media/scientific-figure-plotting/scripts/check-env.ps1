#requires -Version 5.1
<#
check-env.ps1 - read-only environment gate for the scientific-figure-plotting skill (Python-only route).
Checks (no writes, no installs, no registry changes):
  1) Windows version / 64-bit
  2) Python interpreters on this host (PATH aliases, py launcher, common install dirs)
  3) For each interpreter: numpy / matplotlib / PIL (required) and pandas / scipy / seaborn / openpyxl (optional)
Exit code is always 0; read the printed VERDICT lines.
Usage:  powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'SilentlyContinue'

function Say([string]$text) { Write-Output $text }

# ---------- 1) OS ----------
$is64 = [Environment]::Is64BitOperatingSystem
$v = [Environment]::OSVersion.Version
Say ("OS: Windows " + $v.Major + "." + $v.Minor + " build " + $v.Build + " | 64-bit=" + $is64)

# ---------- 2) locate Python interpreters ----------
$candExes = @()
$cmds = Get-Command python,python3 -All -ErrorAction SilentlyContinue
foreach ($c in $cmds) {
  $p = $null
  if ($c.CommandType -eq 'Alias' -or $c.CommandType -eq 'Function') { $p = $c.Definition }
  elseif ($c.Path) { $p = $c.Path }
  elseif ($c.Source) { $p = $c.Source }
  if ($p) {
    $p = $p.Trim().Trim('"')
    if (($p -match '\.exe$') -and ($p -notmatch '\\WindowsApps\\')) { $candExes += $p }
  }
}

# where.exe also sees PATH entries that Get-Command may miss in Windows PowerShell 5.1
foreach ($wname in @('python', 'python3')) {
  $wlines = & where.exe $wname 2>$null
  foreach ($wl in $wlines) {
    $wp = $wl.Trim()
    if (($wp -match '\.exe$') -and ($wp -notmatch '\\WindowsApps\\')) { $candExes += $wp }
  }
}

$pyLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($pyLauncher -and $pyLauncher.Source) {
  $lines = & $pyLauncher.Source -0p 2>$null
  foreach ($line in $lines) {
    if ($line -match '([A-Za-z]:\\[^\s]*python\.exe)') { $candExes += $Matches[1] }
  }
}

$globRoots = @(
  (Join-Path $env:LOCALAPPDATA 'Programs\Python'),
  $env:ProgramFiles,
  ${env:ProgramFiles(x86)}
)
foreach ($r in $globRoots) {
  if ($r -and (Test-Path -LiteralPath $r)) {
    Get-ChildItem -LiteralPath $r -Directory | Where-Object { $_.Name -like 'Python3*' } | ForEach-Object {
      $exe = Join-Path $_.FullName 'python.exe'
      if (Test-Path -LiteralPath $exe) { $candExes += $exe }
    }
  }
}

# ---------- 3) probe packages ----------
$probeScript = Join-Path $PSScriptRoot 'check_env.py'
if (-not (Test-Path -LiteralPath $probeScript)) {
  Say ('ERROR: helper script not found: ' + $probeScript)
  exit 0
}

$pyInfo = @()
$seen = @{}
foreach ($exe in ($candExes | Select-Object -Unique)) {
  if ($seen.ContainsKey($exe)) { continue }
  $seen[$exe] = $true
  $raw = & $exe $probeScript 2>$null
  $ver = $null; $bits = 0; $pkgs = @{}
  foreach ($ln in $raw) {
    if ($ln -match '^PY\|(\d+\.\d+\.\d+)\|(\d+)\s*$') { $ver = $Matches[1]; $bits = [int]$Matches[2] }
    elseif ($ln -match '^PKG\|([^|]+)\|(.+?)\s*$') { $pkgs[$Matches[1]] = $Matches[2].Trim() }
  }
  if ($ver) {
    $isSandbox = ($exe -match 'sandbox_runtime')
    $core = (($pkgs['numpy'] -ne $null -and $pkgs['numpy'] -ne 'MISSING') -and ($pkgs['matplotlib'] -ne $null -and $pkgs['matplotlib'] -ne 'MISSING') -and ($pkgs['PIL'] -ne $null -and $pkgs['PIL'] -ne 'MISSING'))
    $pyInfo += [pscustomobject]@{ Exe = $exe; Ver = $ver; Bits = $bits; IsSandbox = $isSandbox; Pkgs = $pkgs; CoreOK = $core }
  }
}

if ($pyInfo.Count -gt 0) {
  Say 'Python interpreters found:'
  foreach ($p in $pyInfo) {
    $tag = ''
    if ($p.IsSandbox) { $tag = '  [agent sandbox runtime]' }
    if ($p.CoreOK) { $tag = $tag + '  <-- numpy+matplotlib+PIL: OK' }
    Say ('  - ' + $p.Ver + ' (' + $p.Bits + '-bit) ' + $p.Exe + $tag)
    $names = @('numpy','matplotlib','PIL','pandas','scipy','seaborn','openpyxl')
    $parts = @()
    foreach ($n in $names) {
      $verPkg = 'MISSING'
      if ($p.Pkgs.ContainsKey($n)) { $verPkg = $p.Pkgs[$n] }
      $parts += ($n + '=' + $verPkg)
    }
    Say ('      ' + ($parts -join '  '))
  }
} else {
  Say 'Python interpreters found: NONE'
}

# ---------- Verdict ----------
Say '--- VERDICT ---'
$best = $null
foreach ($p in $pyInfo) { if ($p.CoreOK -and (-not $p.IsSandbox)) { $best = $p; break } }
if (-not $best) { foreach ($p in $pyInfo) { if ($p.CoreOK) { $best = $p; break } } }

if ($best) {
  $where = 'system Python'
  if ($best.IsSandbox) { $where = 'agent sandbox Python' }
  Say ('ROUTE_PYTHON = READY  (' + $where + ' ' + $best.Ver + ': numpy + matplotlib + PIL found; scripts/figstyle.py + selftest.py can run)')
  $opt = @()
  foreach ($n in @('pandas','scipy','seaborn','openpyxl')) {
    $st = 'missing'
    if ($best.Pkgs.ContainsKey($n) -and $best.Pkgs[$n] -ne 'MISSING') { $st = $best.Pkgs[$n] }
    $opt += ($n + '=' + $st)
  }
  Say ('OPTIONAL: ' + ($opt -join '  ') + '  (missing optional packages are fine: use stdlib csv + numpy instead)')
} elseif ($pyInfo.Count -gt 0) {
  Say 'ROUTE_PYTHON = PARTIAL  (Python found but numpy+matplotlib+PIL are not all importable; do not promise plots before fixing the stack)'
} else {
  Say 'ROUTE_PYTHON = BLOCKED  (no Python found)'
}
Say 'Note: this script never installs anything. Origin is NOT required for this skill.'
exit 0