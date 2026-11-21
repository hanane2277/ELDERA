param([string]$TitleLike = "*Visual Studio Code*", [int]$Seconds = 25)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class W {
  public delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(P cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out RECT r, int s);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  public static List<IntPtr> Visible() {
    var r = new List<IntPtr>();
    EnumWindows((h, l) => { if (IsWindowVisible(h) && !IsIconic(h)) r.Add(h); return true; }, IntPtr.Zero);
    return r;
  }
  public static string Title(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
  public static uint Pid(IntPtr h) { uint p; GetWindowThreadProcessId(h, out p); return p; }
}
"@
[W]::SetProcessDPIAware() | Out-Null
$p = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like $TitleLike } | Select-Object -First 1
if (-not $p) { Write-Output "WINDOW NOT FOUND: $TitleLike"; exit 1 }
$h = $p.MainWindowHandle
# Windows that float on top (Android emulator, the Claude app) would cover the picture: minimise them for a moment.
$claudePids = @(Get-Process claude -ErrorAction SilentlyContinue | ForEach-Object Id)
$onTop = @([W]::Visible() | Where-Object {
  $t = [W]::Title($_)
  ($t -like "Android Emulator*") -or ($claudePids -contains [int][W]::Pid($_))
})
foreach ($o in $onTop) { [W]::ShowWindow($o, 6) | Out-Null }
[W]::ShowWindow($h, 3) | Out-Null          # maximise
[W]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Seconds $Seconds
foreach ($o in $onTop) { [W]::ShowWindow($o, 9) | Out-Null }
