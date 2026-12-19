<#
.SYNOPSIS
  Start all recorders for the shooting-latency experiment as detached background processes.

  Salty's PC  (reference clock):  .\start_shooting.ps1 -Role reference
  Other PC    (paired to Salty):  .\start_shooting.ps1 -Role client
  The packet-capture interface is found automatically (the adapter that carries internet traffic).
  If Npcap only allows administrators, the script restarts itself as administrator (one Windows prompt).
  If Npcap is missing (winget's Wireshark install skips it), it says so. Details: capture_diag.txt in the output folder.
  -Interface <n or \Device\NPF_{...}> only overrides the automatic choice.
                                  (-RefIp defaults to Salty's PC, 192.168.1.225)

  Each PC records:
    - clock_sync.py   (serve on Salty's PC / client on the other PC)
    - input_logger.py (fire-button presses; mouse buttons + optional -Keys)
    - audio_recorder.py (loopback = the game sound this PC plays)
    - tshark packet capture (headers only)
  Output: experiments\shooting_latency\data\<Session>\<host>\...   Stop with .\stop_shooting.ps1

.EXAMPLE
  .\start_shooting.ps1 -Role reference
  .\start_shooting.ps1 -Role client -RefIp 192.168.1.50 -Keys space
#>
param(
  [ValidateSet("", "reference", "client")][string]$Role = "",
  [string]$RefIp = "192.168.1.225",   # Salty's PC
  [string]$Interface = "",
  [string]$Session = (Get-Date -Format "yyyyMMdd"),
  [string]$Keys = "",
  [string]$AudioDevice = "",
  [switch]$Elevated    # set by the script itself when it restarts as administrator
)
$here = $PSScriptRoot
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if ($Elevated) { Write-Host "Running as administrator (needed for the packet capture on this PC)." -ForegroundColor Cyan }
if (-not $Role) {
  Write-Host "Which PC is this?"
  Write-Host "  1 = Salty's PC (reference clock)"
  Write-Host "  2 = the other PC (client, pairs to $RefIp)"
  $choice = Read-Host "Type 1 or 2"
  if ($choice -eq "1") { $Role = "reference" } elseif ($choice -eq "2") { $Role = "client" }
  else { Write-Host "Unknown choice '$choice'." -ForegroundColor Red; exit 1 }
}
if ($Role -eq "client" -and -not $RefIp) { Write-Host "-RefIp <Salty's PC IP> is required for -Role client" -ForegroundColor Red; exit 1 }
$pyCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pyCmd) { Write-Host "Python not found on PATH. Install Python 3.11+ (tick 'Add to PATH')." -ForegroundColor Red; exit 1 }
$python = $pyCmd.Source

# ---- Packet capture: tshark and its interface are found automatically (no -Interface needed) ----
function Find-Tshark {
  $c = @("$env:ProgramFiles\Wireshark\tshark.exe", "${env:ProgramFiles(x86)}\Wireshark\tshark.exe")
  $reg = Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Wireshark*", "HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Wireshark*" -ErrorAction SilentlyContinue |
         Where-Object { $_.InstallLocation } | ForEach-Object { Join-Path $_.InstallLocation "tshark.exe" }
  $onPath = (Get-Command tshark -ErrorAction SilentlyContinue).Source
  return @($c + $reg + $onPath) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
}
# The adapter that carries internet traffic: the route to a public IP, else the default route.
function Get-InternetAdapter {
  $idx = $null
  try { $idx = (Find-NetRoute -RemoteIPAddress "8.8.8.8" -ErrorAction Stop | Select-Object -First 1).InterfaceIndex } catch {}
  if (-not $idx) {
    $r = Get-NetRoute -DestinationPrefix "0.0.0.0/0" -ErrorAction SilentlyContinue | Sort-Object { $_.RouteMetric + $_.InterfaceMetric } | Select-Object -First 1
    if ($r) { $idx = $r.InterfaceIndex }
  }
  if ($idx) { return Get-NetAdapter -InterfaceIndex $idx -ErrorAction SilentlyContinue }
}
# Picks the internet adapter out of a "tshark -D" listing; returns its \Device\NPF_{GUID} name (stable, unlike the number) or "".
function Select-CaptureInterface($list) {
  $ad = Get-InternetAdapter
  $cands = @()
  if ($ad) { $cands += $ad }
  $cands += Get-NetAdapter -Physical -ErrorAction SilentlyContinue | Where-Object { $_.Status -eq "Up" }   # fallback
  foreach ($a in $cands) {
    $line = $list | Where-Object { $_ -match [regex]::Escape($a.InterfaceGuid.Trim("{}")) } | Select-Object -First 1
    if (-not $line) { $line = $list | Where-Object { $_ -match [regex]::Escape("($($a.Name))") } | Select-Object -First 1 }
    if ($line -match '(\\Device\\NPF_\{[0-9A-Fa-f-]+\})') { Write-Host "Capture interface: $($a.Name) - $($a.InterfaceDescription)"; return $Matches[1] }
  }
  return ""
}
$tshark = Find-Tshark
# Npcap is the capture driver tshark needs. "winget install Wireshark" does NOT install it (its licence forbids silent installs).
$npcap = Get-Service npcap -ErrorAction SilentlyContinue
$npcapAdminOnly = (Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Services\npcap\Parameters" -ErrorAction SilentlyContinue).AdminOnly -eq 1
$capProblem = ""; $list = @()
if (-not $tshark) { $capProblem = "no_tshark" }
elseif (-not $npcap) { $capProblem = "no_npcap" }
elseif ($npcapAdminOnly -and -not $isAdmin) {
  # Npcap was installed with "administrators only": restart this whole window as administrator (one Windows prompt).
  Write-Host "Npcap on this PC only lets administrators capture packets. Restarting as administrator - click Yes in the Windows prompt..." -ForegroundColor Yellow
  $argList = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-NoExit", "-File", "`"$PSCommandPath`"", "-Elevated", "-Role", $Role, "-RefIp", $RefIp, "-Session", $Session)
  if ($Interface) { $argList += @("-Interface", "`"$Interface`"") }
  if ($Keys) { $argList += @("-Keys", "`"$Keys`"") }
  if ($AudioDevice) { $argList += @("-AudioDevice", "`"$AudioDevice`"") }
  try { Start-Process powershell -Verb RunAs -ArgumentList $argList -ErrorAction Stop; Write-Host "Continuing in the administrator window. You can close this one."; exit 0 }
  catch { Write-Host "The Windows prompt was declined - recording WITHOUT packet capture." -ForegroundColor Red; $capProblem = "declined" }
}
if (-not $capProblem -and -not $Interface) {
  $list = @(& $tshark -D 2>$null)
  $Interface = Select-CaptureInterface $list
  if (-not $Interface) {
    $capProblem = "no_match"
    Write-Host "Could not match the internet adapter to a capture interface. tshark -D says:" -ForegroundColor Red
    $list | ForEach-Object { Write-Host "   $_" }
  }
}
& $python -c "import pyaudiowpatch" 2>$null
if ($LASTEXITCODE -ne 0) { Write-Host "Missing audio library. Run:  pip install pyaudiowpatch" -ForegroundColor Red; exit 1 }

$out = Join-Path $here ("data\{0}\{1}" -f $Session, $env:COMPUTERNAME)
New-Item -ItemType Directory -Force -Path $out | Out-Null
Remove-Item (Join-Path $out "STOP") -ErrorAction SilentlyContinue   # stale stop flag from a previous run
$pidFile = Join-Path $out "shooting_pids.json"
if (Test-Path $pidFile) {
  $old = Get-Content $pidFile -Raw | ConvertFrom-Json
  $alive = $old.PSObject.Properties.Value | Where-Object { $_ -is [int] -or $_ -is [long] } | Where-Object { Get-Process -Id $_ -ErrorAction SilentlyContinue }
  if ($alive) { Write-Warning "Already running (PIDs $($alive -join ', ')). Run .\stop_shooting.ps1 first."; exit 1 }
}

$procs = [ordered]@{}
if ($Role -eq "reference") {
  $procs.clock = Start-Process $python -PassThru -WindowStyle Normal -ArgumentList @("`"$here\clock_sync.py`"", "serve")
} else {
  $procs.clock = Start-Process $python -PassThru -WindowStyle Normal -ArgumentList @("`"$here\clock_sync.py`"", "client", "--ref", $RefIp, "--out", "`"$out`"")
}
$inArgs = @("`"$here\input_logger.py`"", "--out", "`"$out`"")
if ($Keys) { $inArgs += @("--keys", $Keys) }
$procs.inputs = Start-Process $python -PassThru -WindowStyle Minimized -ArgumentList $inArgs
$auArgs = @("`"$here\audio_recorder.py`"", "--out", "`"$out`"")
if ($AudioDevice) { $auArgs += @("--device", "`"$AudioDevice`"") }
$procs.audio = Start-Process $python -PassThru -WindowStyle Minimized -ArgumentList $auArgs

$tsErr = Join-Path $out "tshark_errors.txt"
if ($capProblem -eq "no_tshark") {
  Write-Host "`n[!!] NO PACKET CAPTURE: Wireshark (tshark) is not installed on this PC." -ForegroundColor Red
  Write-Host "     1) Install Npcap from https://npcap.com/#download (leave 'Restrict ... to Administrators only' UNticked)." -ForegroundColor Red
  Write-Host "     2) Install Wireshark:  winget install WiresharkFoundation.Wireshark    3) Run this again." -ForegroundColor Red
} elseif ($capProblem -eq "no_npcap") {
  Write-Host "`n[!!] NO PACKET CAPTURE: Wireshark is installed, but its capture driver Npcap is NOT." -ForegroundColor Red
  Write-Host "     (Installing Wireshark with winget skips Npcap.) Install it once from https://npcap.com/#download" -ForegroundColor Red
  Write-Host "     with the default options - leave 'Restrict Npcap driver's access to Administrators only' UNticked - then run this again." -ForegroundColor Red
} elseif ($capProblem) {
  Write-Host "`n[!!] NO PACKET CAPTURE this session (see the message above)." -ForegroundColor Red
} else {
  $pcap = Join-Path $out ("shoot_{0}_{1}.pcapng" -f $env:COMPUTERNAME, (Get-Date -Format "HHmmss"))
  $filter = "udp and not port 53 and not port 5353 and not port 1900 and not port 137 and not port 138 and not port 67 and not port 68 and not port 123"
  # -a duration: safety stop after 4 h in case it is never stopped
  $tsArgs = @("-i", "`"$Interface`"", "-f", "`"$filter`"", "-s", "96", "-B", "64", "-a", "duration:14400", "-w", "`"$pcap`"")
  $procs.tshark = Start-Process $tshark -PassThru -WindowStyle Hidden -RedirectStandardError $tsErr -ArgumentList $tsArgs
  Start-Sleep -Seconds 2
  if (-not (Get-Process -Id $procs.tshark.Id -ErrorAction SilentlyContinue)) {
    $procs.Remove("tshark"); $capProblem = "tshark_exited"
    Write-Host "`n[!!] tshark stopped at once. Its message:" -ForegroundColor Red
    Get-Content $tsErr -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "     $_" -ForegroundColor Red }
  }
}
# Diagnostics for the packet capture, so the setup can be checked from the other PC.
@("time: $(Get-Date -Format o)", "admin: $isAdmin", "tshark: $tshark", "npcap service: $(if ($npcap) { $npcap.Status } else { 'NOT INSTALLED' })",
  "npcap admin-only: $npcapAdminOnly", "interface: $Interface", "problem: $(if ($capProblem) { $capProblem } else { 'none' })", "tshark -D:") + ($list | ForEach-Object { "  $_" }) |
  Out-File -Encoding utf8 (Join-Path $out "capture_diag.txt")

$ids = [ordered]@{ role = $Role; started = (Get-Date).ToString("o") }
foreach ($k in $procs.Keys) { $ids[$k] = $procs[$k].Id }
$ids["admin"] = $isAdmin
if ($procs.Contains("tshark")) { $ids["pcap"] = $pcap }
$ids | ConvertTo-Json | Out-File -Encoding utf8 $pidFile

Start-Sleep -Seconds 4
$ok = $true
foreach ($k in $procs.Keys) {
  if (Get-Process -Id $procs[$k].Id -ErrorAction SilentlyContinue) { Write-Host ("[OK ] {0,-7} pid {1}" -f $k, $procs[$k].Id) }
  else { Write-Host ("[ERR] {0,-7} exited immediately" -f $k) -ForegroundColor Red; $ok = $false }
}
if ($procs.Contains("tshark")) {
  if (Test-Path $pcap) { Write-Host ("[OK ] capture file {0} ({1:N0} bytes so far)" -f (Split-Path $pcap -Leaf), (Get-Item $pcap).Length) }
  else { Write-Host "[ERR] tshark is running but has not created its file yet - see tshark_errors.txt in the output folder" -ForegroundColor Red; $ok = $false }
} else { Write-Host "[ERR] tshark  not running - NO packet capture this session" -ForegroundColor Red; $ok = $false }
Write-Host "`nOutput: $out"
if ($Role -eq "reference") {
  $ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.PrefixOrigin -in "Dhcp", "Manual" -and $_.IPAddress -notlike "169.*" } | Select-Object -First 1).IPAddress
  Write-Host "Salty's PC is the reference clock. Give the other PC this IP:  $ip" -ForegroundColor Cyan
}
if ($ok) { Write-Host "All recorders running. Stop with .\stop_shooting.ps1 -Session $Session" -ForegroundColor Green }
