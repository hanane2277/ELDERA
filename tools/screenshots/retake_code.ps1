$root = "C:\Users\GPC\Projects\ELDERA"
$out = "$root\docs\screenshots"
$and = "android\app\src\main\java\com\eldera\app"
$test = "android\app\src\test\java\com\eldera\app"
# name, file, first line, last line  (code changed after the screenshot was taken: new line ranges, 22 Nov 2026)
$shots = @(
  @("s1-db-schema-users", "database\init\01_schema.sql", 11, 58),
  @("s1-db-schema-reset", "database\init\01_schema.sql", 60, 75),
  @("s1-db-schema-request", "database\init\01_schema.sql", 95, 153),
  @("s1-be-auth-middleware", "backend\src\middleware\auth.js", 1, 48),
  @("s1-be-admin-approval", "backend\src\modules\admin\admin.service.js", 47, 73),
  @("s1-be-routes", "backend\src\modules\admin\admin.routes.js", 1, 47),
  @("s1-and-api", "$and\data\remote\ElderaApi.kt", 1, 68),
  @("s1-and-repository", "$and\data\repository\AuthRepository.kt", 1, 58),
  @("s1-and-screen", "$and\ui\screens\auth\LoginScreen.kt", 42, 106),
  @("s1-and-di", "$and\di\AppContainer.kt", 1, 61),
  @("s1-and-nav", "$and\ui\navigation\ElderaNavHost.kt", 59, 113),
  @("s1-and-tile", "$and\ui\components\DesignA.kt", 136, 186),
  @("s1-and-speaker", "$and\util\Speaker.kt", 1, 70),
  @("s1-and-test-code", "$test\data\repository\RepositoryApiTest.kt", 61, 78),
  @("s2-and-nav-speech", "$and\ui\navigation\ElderaNavHost.kt", 80, 92),
  @("s2-and-new-request-screen", "$and\ui\screens\requests\RequestScreens.kt", 247, 296),
  @("s2-and-recommendation-card", "$and\ui\screens\requests\RequestScreens.kt", 485, 531),
  @("s2-be-test-forward", "backend\tests\api\requests.test.js", 140, 197),
  @("s2-be-timer", "backend\src\server.js", 23, 29),
  @("s3-and-sos-vm", "$and\ui\screens\care\CareViewModels.kt", 53, 112),
  @("s3-and-today", "$and\ui\screens\care\CareViewModels.kt", 316, 340),
  @("s3-and-chat-vm", "$and\ui\screens\care\CareViewModels.kt", 441, 507),
  @("s3-and-container", "$and\di\AppContainer.kt", 100, 153),
  @("s3-and-test-code-sos", "$test\ui\screens\care\CareViewModelsTest.kt", 31, 67),
  @("s3-and-test-code-chat", "$test\ui\screens\care\CareViewModelsTest.kt", 243, 281),
  @("s3-be-sos-recipients", "backend\src\modules\sos\sos.service.js", 1, 37),
  @("s3-be-sos-raise", "backend\src\modules\sos\sos.service.js", 74, 133),
  @("s3-be-test-sos", "backend\tests\api\sos.test.js", 11, 64)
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

