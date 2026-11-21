param([string]$Url, [string]$Out, [string]$TitleLike, [int]$Wait = 6)
# Opens the page in a separate Edge window (own temporary profile, so the user's Edge is untouched),
# captures that window and closes it.
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $edge)) { $edge = "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe" }
$prof = Join-Path $env:TEMP "eldera-shot-edge"
$p = Start-Process $edge -ArgumentList "--user-data-dir=`"$prof`"", "--no-first-run", "--hide-crash-restore-bubble", "--disable-session-crashed-bubble", "--new-window", "--start-maximized", $Url -PassThru
Start-Sleep -Seconds $Wait
& "$PSScriptRoot\capture_window.ps1" -TitleLike $TitleLike -Out $Out
Get-CimInstance Win32_Process -Filter "Name='msedge.exe'" | Where-Object { $_.CommandLine -like "*eldera-shot-edge*" } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
