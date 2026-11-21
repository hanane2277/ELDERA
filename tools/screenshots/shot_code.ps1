param([string]$File, [int]$Line, [string]$Out, [int]$Half = 18)
# Opens the file with VS Code's own command line (no keystrokes are sent to VS Code).
# Opening at line N scrolls N to the middle of the editor, so N = first line + half a screen puts $Line at the top.
$code = "$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd"
& $code -r -g "$($File):1" | Out-Null
Start-Sleep -Milliseconds 1500
if ($Line -gt $Half) {
  & $code -r -g "$($File):$($Line + $Half)" | Out-Null
  Start-Sleep -Milliseconds 1200
}
& "$PSScriptRoot\capture_window.ps1" -Out $Out
