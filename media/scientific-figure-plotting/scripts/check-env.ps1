#requires -Version 5.1
<#
check-env.ps1 - read-only environment gate for the scientific-figure-plotting skill.
Checks (no writes, no installs, no registry changes):
  1) Windows x64
  2) Origin / OriginPro presence (Program Files dirs, registry, COM ProgID, uninstall entries, Start Menu)
  3) Python interpreters and whether a 64-bit Python 3.10-3.12 exists (EditaPlot / DoubaoPlot requirement)
  4) Host skill directories that the EditaPlot-style installer probes
Exit code is always 0; read the printed verdict lines.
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

# ---------- 2) Origin ----------
$originHits = @()
$dirs = @(
  (Join-Path $env:ProgramFiles 'OriginLab'),
  (Join-Path ${env:ProgramFiles(x86)} 'OriginLab'),
  (Join-Path $env:LOCALAPPDATA 'Programs\OriginLab')
)
foreach ($d in $dirs) {
  if ($d -and (Test-Path -LiteralPath $d)) { $originHits += ('dir: ' + $d) }
}
foreach ($k in @('HKLM:\SOFTWARE\OriginLab','HKLM:\SOFTWARE\WOW6432Node\OriginLab','HKCU:\SOFTWARE\OriginLab')) {
  if (Test-Path -LiteralPath $k) { $originHits += ('registry key: ' + $k) }
}
foreach ($prog in @('Origin.Application','Origin.ApplicationSI')) {
  if (Test-Path -LiteralPath ('Registry::HKEY_CLASSES_ROOT\' + $prog)) { $originHits += ('COM ProgID: ' + $prog) }
}
$unKeys = @(
  'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'
)
$un = Get-ItemProperty $unKeys | Where-Object { $_.DisplayName -match '^Origin' -or $_.Publisher -match 'OriginLab' }
foreach ($u in $un) { $originHits += ('uninstall entry: ' + $u.DisplayName + ' ' + $u.DisplayVersion) }
$smRoots = @(
  (Join-Path $env:ProgramData 'Microsoft\Windows\Start Menu\Programs'),
  (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs')
)
$menus = Get-ChildItem $smRoots -Recurse | Where-Object { $_.Name -match '^Origin' }
foreach ($m in $menus) { $originHits += ('start menu: ' + $m.Name) }

$hasOrigin = ($originHits.Count -gt 0)
if ($hasOrigin) {
  Say 'Origin/OriginPro: FOUND'
  $originHits | Select-Object -Unique | ForEach-Object { Say ('  - ' + $_) }
} else {
  Say 'Origin/OriginPro: NOT FOUND'
}

# ---------- 3) Python ----------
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

# py launcher listing
$pyLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($pyLauncher -and $pyLauncher.Source) {
  $lines = & $pyLauncher.Source -0p 2>$null
  foreach ($line in $lines) {
    if ($line -match '([A-Za-z]:\\[^\s]*python\.exe)') { $candExes += $Matches[1] }
  }
}

# common install dirs (no deep recursion)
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

$pyInfo = @()
$seen = @{}
foreach ($exe in ($candExes | Select-Object -Unique)) {
  if ($seen.ContainsKey($exe)) { continue }
  $seen[$exe] = $true
  $raw = & $exe -c "import sys; print('%d.%d.%d|%d' % (sys.version_info[0], sys.version_info[1], sys.version_info[2], sys.maxsize))" 2>$null
  $parsed = $null
  foreach ($ln in $raw) { if ($ln -match '^\s*(\d+)\.(\d+)\.(\d+)\|(\d+)\s*$') { $parsed = $Matches } }
  if ($parsed) {
    $maj = [int]$parsed[1]; $min = [int]$parsed[2]; $pat = [int]$parsed[3]
    $bits = 32
    if ([int64]$parsed[4] -gt 4000000000) { $bits = 64 }
    $isSandbox = ($exe -match 'sandbox_runtime')
    $ok = ($bits -eq 64 -and $maj -eq 3 -and $min -ge 10 -and $min -le 12 -and (-not $isSandbox))
    $pyInfo += [pscustomobject]@{ Exe = $exe; Ver = ("$maj.$min.$pat"); Maj = $maj; Min = $min; Bits = $bits; IsSandbox = $isSandbox; EditaPlotOK = $ok }
  }
}

if ($pyInfo.Count -gt 0) {
  Say 'Python interpreters found:'
  foreach ($p in $pyInfo) {
    $tag = ''
    if ($p.EditaPlotOK) { $tag = '  <-- 64-bit 3.10-3.12: OK for EditaPlot/DoubaoPlot' }
    if ($p.IsSandbox) { $tag = '  [agent sandbox runtime - not a system Python]' }
    Say ('  - ' + $p.Ver + ' (' + $p.Bits + '-bit) ' + $p.Exe + $tag)
  }
} else {
  Say 'Python interpreters found: NONE'
}

$hasEditaPlotPy = $false
foreach ($p in $pyInfo) { if ($p.EditaPlotOK) { $hasEditaPlotPy = $true } }
if ($hasEditaPlotPy) { Say 'EditaPlot Python (64-bit 3.10-3.12): FOUND' } else { Say 'EditaPlot Python (64-bit 3.10-3.12): NOT FOUND' }

$hasAnyPy310 = $false
$hasSandboxPy = $false
foreach ($p in $pyInfo) {
  if ($p.IsSandbox) { $hasSandboxPy = $true }
  if ((-not $p.IsSandbox) -and $p.Maj -eq 3 -and $p.Min -ge 10) { $hasAnyPy310 = $true }
}

# ---------- 4) Host skill directories ----------
$doubaoUserSkills = Join-Path $env:LOCALAPPDATA 'Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills'
$codexSkills = Join-Path $env:USERPROFILE '.codex\skills'
$doubaoSkills = Join-Path $env:USERPROFILE '.doubao\skills'
$repoSkills = ('D:\' + [char]0x817E + [char]0x8BAF + 'AI\skills')
Say 'Skill directories (existence only):'
foreach ($pair in @(
    @('doubao-work .user_skills', $doubaoUserSkills),
    @('doubao ~/.doubao/skills', $doubaoSkills),
    @('codex ~/.codex/skills', $codexSkills),
    @('AI-Skills repo (D:)', $repoSkills)
  )) {
  $exists = 'no'
  if (Test-Path -LiteralPath $pair[1]) { $exists = 'yes' }
  Say ('  - ' + $pair[0] + ': ' + $exists + '  [' + $pair[1] + ']')
}

# ---------- Verdict ----------
Say '--- VERDICT ---'
if ($hasOrigin -and $hasEditaPlotPy) {
  Say 'ROUTE_ORIGIN = READY  (Origin found + 64-bit Python 3.10-3.12 found; EditaPlot / DoubaoPlot can be installed)'
} elseif ($hasOrigin) {
  Say 'ROUTE_ORIGIN = BLOCKED  (Origin found, but no 64-bit Python 3.10-3.12; ask user before installing Python)'
} else {
  Say 'ROUTE_ORIGIN = BLOCKED  (Origin/OriginPro not installed; EditaPlot-family skills cannot render .opju on this PC)'
}
if ($hasAnyPy310) {
  Say 'ROUTE_PYTHON = READY  (system Python 3.10+ found; use matplotlib / seaborn / R ggplot2 plotting skills)'
} elseif ($hasSandboxPy) {
  Say 'ROUTE_PYTHON = SANDBOX_ONLY  (agent sandbox Python found; no system Python 3.10+; check matplotlib inside sandbox before promising plots)'
} else {
  Say 'ROUTE_PYTHON = BLOCKED  (no Python 3.10+ found; install Python or R first)'
}
Say 'Note: this script never installs anything. For Origin route see media/scientific-figure-plotting/SKILL.md section 2.'
exit 0