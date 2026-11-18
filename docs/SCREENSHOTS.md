# Screenshot checklist (for Chapter 5, SDD, STD, User Manual)

Save files in `docs/screenshots/` using the file name given. I will tell you at the end of each
sprint exactly which file and which lines to capture; this list grows as code is written.

Tip for code screenshots: VS Code / Android Studio, light theme, font size ≥ 14, hide the minimap,
show line numbers, max ~40 lines per screenshot.

## Environment (Chapter 3 / 5)
- [ ] `env-docker-mysql.png` — Docker Desktop showing the `eldera-mysql` container running
- [ ] `env-android-studio.png` — Android Studio with the project open + emulator running
- [ ] `env-backend-running.png` — terminal with `npm run dev` showing the server started

## Sprint 1 — User Management

### Part 1: Database
- [ ] `s1-db-docker.png` — Docker Desktop → Containers, `eldera-mysql` running (green)
- [ ] `s1-db-tests.png` — Git Bash: `bash database/tests/run_db_tests.sh`, showing "Result: 30 passed, 0 failed"
- [ ] `s1-db-schema-users.png` — `database/init/01_schema.sql`, the `CREATE TABLE users` block (≈ lines 13–55)
- [ ] `s1-db-schema-request.png` — `01_schema.sql`, `CREATE TABLE service_request` + `caregiver_recommendation` (≈ lines 78–140)
- [ ] `s1-db-erd.png` — MySQL Workbench → Database → Reverse Engineer → all 12 tables (this is the new ERD v2 for Chapter 4 / SDD)
- [ ] `s1-db-admin-seed.png` — Workbench query `SELECT user_id,name,email,user_type,LEFT(password_hash,20) FROM users;` showing the hashed admin password

### Part 2: Backend
Code (Chapter 5 — "Coding of System Main Functions"):
- [ ] `s1-be-structure.png` — VS Code Explorer with `backend/src` fully expanded (shows the layered architecture: config, db, middleware, modules, repositories, utils)
- [ ] `s1-be-auth-middleware.png` — `backend/src/middleware/auth.js` lines 1–47 (JWT authentication + RBAC `authorize`)
- [ ] `s1-be-auth-service.png` — `backend/src/modules/auth/auth.service.js` lines 1–35 (register + login)
- [ ] `s1-be-password.png` — `backend/src/utils/password.js` lines 1–21 (bcrypt + password policy)
- [ ] `s1-be-register-schema.png` — `backend/src/modules/auth/auth.schemas.js` lines 1–28 (input validation)
- [ ] `s1-be-admin-approval.png` — `backend/src/modules/admin/admin.service.js` lines 45–72 (deactivate + approve caregiver)
- [ ] `s1-be-routes.png` — `backend/src/modules/admin/admin.routes.js` lines 1–47 (RBAC applied with `authorize('admin')`)

Testing (Chapter 5 testing section + STD):
- [ ] `s1-be-tests.png` — terminal: `cd backend && npm test` → "Tests: 78 passed"
- [ ] `s1-be-coverage.png` — terminal: `npm run test:coverage` → coverage table
- [ ] `s1-be-test-code.png` — `backend/tests/api/auth.test.js` lines 56–73 (parameterised invalid-input tests = EP/BVA evidence)

Running API (Postman):
- [ ] `s1-pm-register.png` — "Register elderly user" → 201 response
- [ ] `s1-pm-register-invalid.png` — "Register with invalid data" → 400 with the `details` list
- [ ] `s1-pm-login.png` — "Login admin" → 200 with token
- [ ] `s1-pm-forbidden.png` — "Elderly tries admin endpoint" → 403
- [ ] `s1-pm-approve.png` — "Approve caregiver" → 200, `approvalStatus: approved`
- [ ] `s1-be-health.png` — browser at http://localhost:3000/api/health

### Part 3: Android app
App screens (take on the emulator with the camera button in the emulator toolbar, or Android Studio → Running Devices → camera icon). Chapter 5 "Interfaces of System Main Functions" + User Manual:
- [ ] `s1-app-login.png` — Login screen (empty)
- [ ] `s1-app-login-error.png` — Login with a wrong password → red "Invalid email or password" banner
- [ ] `s1-app-register-role.png` — Create an account → "Who are you?" role cards
- [ ] `s1-app-register-form.png` — Register as Elderly User form (scroll to show the health & emergency section)
- [ ] `s1-app-register-errors.png` — Tap Create Account with invalid data → red messages under the fields
- [ ] `s1-app-register-success.png` — back on Login with the green "Account created" banner
- [ ] `s1-app-elderly-home.png` — Elderly dashboard (SOS card + quick-action tiles)
- [ ] `s1-app-caregiver-pending.png` — caregiver logged in before approval → "Waiting for approval"
- [ ] `s1-app-caregiver-home.png` — the same caregiver after approval → caregiver dashboard
- [ ] `s1-app-family-home.png` — Family dashboard
- [ ] `s1-app-profile.png` — My Profile (elderly, shows medical notes / emergency contact)
- [ ] `s1-app-edit-profile.png` — Edit Profile form
- [ ] `s1-app-change-password.png` — Change Password with the green success banner
- [ ] `s1-app-admin-users.png` — Administrator Panel → Users tab (with role filter chips)
- [ ] `s1-app-admin-pending.png` — Administrator Panel → Pending tab with Approve / Reject
- [ ] `s1-app-admin-reject.png` — Reject dialog with a reason typed
- [ ] `s1-app-admin-user-detail.png` — User Details (Edit / Deactivate buttons)
- [ ] `s1-app-admin-deactivate.png` — Deactivate confirmation dialog
- [ ] `s1-app-notifications.png` — caregiver's Notifications screen showing "Account approved"

Code (Chapter 5 — show the MVVM + Repository layers), all paths under `android/app/src/main/java/com/eldera/app/`:
- [ ] `s1-and-structure.png` — Android Studio Project view (Android mode) with `data`, `di`, `ui`, `util` expanded
- [ ] `s1-and-api.png` — `data/remote/ElderaApi.kt` lines 1–61 (Retrofit API interface)
- [ ] `s1-and-safecall.png` — `data/remote/ApiResult.kt` lines 1–68 (error handling + session end)
- [ ] `s1-and-repository.png` — `data/repository/AuthRepository.kt` lines 1–67 (Repository layer)
- [ ] `s1-and-viewmodel.png` — `ui/screens/auth/LoginViewModel.kt` lines 1–49 (ViewModel layer)
- [ ] `s1-and-screen.png` — `ui/screens/auth/LoginScreen.kt` lines 39–87 (View layer, Compose)
- [ ] `s1-and-di.png` — `di/AppContainer.kt` lines 1–58 (dependency injection, JWT interceptor)
- [ ] `s1-and-nav.png` — `ui/navigation/ElderaNavHost.kt` lines 28–70 (navigation by role)
- [ ] `s1-and-validators.png` — `util/Validators.kt` lines 1–70 (client-side validation)

Testing:
- [ ] `s1-and-tests.png` — Android Studio: right-click `app/src/test` → Run 'Tests in test' → green bar "29 passed"
  (or terminal `./gradlew testDebugUnitTest` then open `android/app/build/reports/tests/testDebugUnitTest/index.html` in a browser and screenshot it)
- [ ] `s1-and-test-code.png` — `android/app/src/test/java/com/eldera/app/data/repository/RepositoryApiTest.kt` lines 59–76 (login + JWT header test)

## Sprint 2 — Care Services
- (filled in when Sprint 2 code is done; must include the recommendation engine scoring function)

## Sprint 3 — Communication & Safety
- (filled in when Sprint 3 code is done)

## Sprint 4 — Monitoring, Integration & Release
- (filled in when Sprint 4 code is done)

## Testing
- (black-box test evidence and UAT form results)
