$root = "C:\Users\GPC\Projects\ELDERA"
$out = "$root\docs\screenshots"
$and = "android\app\src\main\java\com\eldera\app"
$test = "android\app\src\test\java\com\eldera\app"
# name, file, first line, last line  (code changed after the screenshot was taken: new line ranges, 22 Nov 2026)
$shots = @(
  @("s4-be-link-request", "backend\src\modules\family\family.service.js", 36, 93),
  @("s4-be-overview", "backend\src\modules\family\family.service.js", 104, 161),
  @("s4-be-monitoring", "backend\src\repositories\monitoringRepository.js", 60, 94),
  @("s4-be-admin-route", "backend\src\modules\admin\admin.routes.js", 56, 70),
  @("s4-be-test-code", "backend\tests\api\family.test.js", 11, 60),
  @("s4-and-links-vm", "$and\ui\screens\family\FamilyViewModels.kt", 44, 108),
  @("s4-and-dashboard", "$and\ui\screens\family\FamilyScreens.kt", 295, 360),
  @("s4-and-test-code", "$test\ui\screens\family\FamilyViewModelsTest.kt", 69, 120),
  @("cr39-be-wellbeing-model", "backend\src\modules\wellbeing\wellbeing.model.js", 1, 66),
  @("cr39-be-wellbeing-alerts", "backend\src\modules\wellbeing\wellbeing.service.js", 80, 136),
  @("cr40-and-offline-sms", "$and\util\EmergencySms.kt", 22, 60),
  @("cr41-be-health", "backend\src\modules\health\health.service.js", 1, 50)
)
$only = @($args); if ($only.Count -gt 0) { $shots = @($shots | Where-Object { $only -contains $_[0] }) }
$perShot = 35
foreach ($s in $shots) {
  $name, $file, $first, $last = $s
  Get-ChildItem "$out\$name.png", "$out\$name-*.png" -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "^$([regex]::Escape($name))(-\d+)?\.png$" } | Remove-Item
  $parts = [math]::Ceiling(($last - $first + 1) / $perShot)
  for ($i = 0; $i -lt $parts; $i++) {
    $start = $first + $i * $perShot
    $file_name = if ($parts -eq 1) { "$name.png" } else { "$name-$($i + 1).png" }
    & "$PSScriptRoot\shot_code.ps1" -File "$root\$file" -Line $start -Out "$out\$file_name"
  }
}

