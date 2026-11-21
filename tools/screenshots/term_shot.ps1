param([string]$Dir, [string]$Command, [string]$Out, [int]$Wait = 20, [string]$Title = "ELDERA", [string]$Pre = "", [string]$Shown = "", [switch]$NoCrop)
# Opens a real Windows PowerShell console, types the command into it, waits, captures the window, closes it.
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class F { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); }
"@
$cmdEsc = $Command -replace "'", "''"
if (-not $Shown) { $Shown = $Command }
$shownEsc = $Shown -replace "'", "''"
$script = "`$host.UI.RawUI.WindowTitle = '$Title'; mode con cols=170 lines=48; Set-Location '$Dir'; $Pre; Clear-Host; Write-Host ('PS ' + (Get-Location).Path + '> ' + '$shownEsc'); Invoke-Expression '$cmdEsc'"
$enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($script))
$p = Start-Process conhost.exe -ArgumentList "powershell.exe -NoExit -EncodedCommand $enc" -PassThru
Start-Sleep -Seconds 3
Start-Sleep -Seconds $Wait
& "$PSScriptRoot\capture_window.ps1" -TitleLike "$Title*" -Out $Out | Out-Null
Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id)" | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue

if (-not $NoCrop) {
  # Trim the empty console area below the last line of output (keep a small margin).
  $bmp = [System.Drawing.Bitmap]::FromFile($Out)
  $bg = $bmp.GetPixel(400, $bmp.Height - 5)
  $last = 60
  for ($y = $bmp.Height - 1; $y -gt 40; $y -= 2) {
    $hit = $false
    for ($x = 0; $x -lt $bmp.Width - 40; $x += 3) {
      $c = $bmp.GetPixel($x, $y)
      if ([math]::Abs($c.R - $bg.R) + [math]::Abs($c.G - $bg.G) + [math]::Abs($c.B - $bg.B) -gt 60) { $hit = $true; break }
    }
    if ($hit) { $last = $y; break }
  }
  $h = [math]::Min($bmp.Height, $last + 30)
  $crop = $bmp.Clone((New-Object System.Drawing.Rectangle 0, 0, $bmp.Width, $h), $bmp.PixelFormat)
  $bmp.Dispose()
  $crop.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $crop.Dispose()
}
Write-Output "saved $Out"
