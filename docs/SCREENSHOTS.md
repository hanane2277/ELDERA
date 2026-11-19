# Screenshot checklist (for Chapter 5, SDD, STD, User Manual)

Save every file in `docs/screenshots/` with the file name given (PNG).
Line numbers were checked against the code on 19 Nov 2026 (after CR-27); if the code changes, they are updated here.

Tips for code screenshots: Android Studio / VS Code, **light theme**, font size ≥ 14, minimap hidden,
line numbers shown, at most ~45 lines per screenshot. App screenshots: emulator toolbar → camera button,
or the Running Devices panel → camera icon.

## Environment (Chapter 3 / 5)
- [ ] `env-docker-mysql.png`: Docker Desktop → Containers, `eldera-mysql` running (green)
- [ ] `env-android-studio.png`: Android Studio with the project open and the emulator showing the app
- [ ] `env-backend-running.png`: terminal with `npm start`: "ELDERA API listening on http://localhost:3000 (database: connected)"

## Sprint 1: User Management

### Part 1: Database
- [ ] `s1-db-tests.png`: Git Bash: `bash database/tests/run_db_tests.sh` → "Result: 34 passed, 0 failed"
- [ ] `s1-db-schema-users.png`: `database/init/01_schema.sql` lines 11–57 (`CREATE TABLE users`, with `username` and unique phone)
- [ ] `s1-db-schema-reset.png`: `01_schema.sql` lines 59–74 (`CREATE TABLE password_reset`, CR-26)
- [ ] `s1-db-schema-request.png`: `01_schema.sql` lines 94–151 (`service_request` + `caregiver_recommendation`)
- [ ] `s1-db-erd.png`: MySQL Workbench → Database → Reverse Engineer → all **13** tables (new ERD v2 for Chapter 4 / SDD)
- [ ] `s1-db-users-table.png`: Workbench query `SELECT user_id, name, username, email, phone_number, user_type, LEFT(password_hash,20) FROM users;` (hashed passwords)

### Part 2: Backend
Code (Chapter 5, "Coding of System Main Functions"):
- [ ] `s1-be-structure.png`: VS Code / Android Studio Explorer with `backend/src` fully expanded (layers: config, db, middleware, modules, repositories, utils)
- [ ] `s1-be-auth-middleware.png`: `backend/src/middleware/auth.js` lines 1–47 (JWT authentication + RBAC `authorize`)
- [ ] `s1-be-auth-service.png`: `backend/src/modules/auth/auth.service.js` lines 1–54 (unique checks, register, login by email/phone/username)
- [ ] `s1-be-forgot-password.png`: `auth.service.js` lines 56–104 (6-digit code, hashing, expiry, attempts)
- [ ] `s1-be-identifier.png`: `backend/src/repositories/userRepository.js` lines 32–52 (`findByIdentifier`: email / phone / username)
- [ ] `s1-be-password.png`: `backend/src/utils/password.js` lines 1–22 (bcrypt + password policy)
- [ ] `s1-be-register-schema.png`: `backend/src/modules/auth/auth.schemas.js` lines 1–51 (input validation, required fields)
- [ ] `s1-be-admin-approval.png`: `backend/src/modules/admin/admin.service.js` lines 47–74 (deactivate + approve caregiver)
- [ ] `s1-be-routes.png`: `backend/src/modules/admin/admin.routes.js` lines 1–47 (RBAC with `authorize('admin')`)

Testing (Chapter 5 testing section + STD):
- [ ] `s1-be-tests.png`: terminal `cd backend` → `npm test` → "Tests: 116 passed, 116 total"
- [ ] `s1-be-coverage.png`: terminal `npm run test:coverage` → coverage table
- [ ] `s1-be-test-code.png`: `backend/tests/api/auth.test.js` lines 56–73 (parameterised invalid-input tests = EP/BVA evidence)
- [ ] `s1-be-test-reset.png`: `backend/tests/api/loginAndReset.test.js` lines 120–155 (login with email / phone / username)

Running API (Postman; import `backend/postman/ELDERA_Sprint1.postman_collection.json`):
- [ ] `s1-pm-register.png`: "Register elderly user" → 201
- [ ] `s1-pm-register-invalid.png`: "Register with invalid data" → 400 with the `details` list
- [ ] `s1-pm-login.png`: "Login admin" → 200 with token
- [ ] `s1-pm-login-username.png`: "Login elderly with username" → 200
- [ ] `s1-pm-forgot.png`: "Forgot password: send code" → 200
- [ ] `s1-pm-forbidden.png`: "Elderly tries admin endpoint" → 403
- [ ] `s1-pm-approve.png`: "Approve caregiver" → 200, `approvalStatus: approved`
- [ ] `s1-be-health.png`: browser at http://localhost:3000/api/health
- [ ] `s1-be-dev-email.png`: backend terminal showing the "[DEV E-MAIL, not sent]" box with a reset code

### Part 3: Android app
App screens (Chapter 5 "Interfaces of System Main Functions" + User Manual):
- [ ] `s1-app-icon.png`: phone home screen with the ELDERA icon
- [ ] `s1-app-splash.png`: Splash screen
- [ ] `s1-app-login.png`: Login screen (empty)
- [ ] `s1-app-login-error.png`: wrong password → red "Incorrect login details or password"
- [ ] `s1-app-register-role.png`: Create an account → "Who are you?" role cards
- [ ] `s1-app-register-form.png`: Register as Elderly User form (health & emergency section visible)
- [ ] `s1-app-register-errors.png`: Create Account with empty fields → red "… is required" messages
- [ ] `s1-app-register-success.png`: back on Login with the green "Account created" banner
- [ ] `s1-app-forgot-1.png`: Forgot Password step 1 (Send Code)
- [ ] `s1-app-forgot-2.png`: Forgot Password step 2 (code + new password)
- [ ] `s1-app-forgot-done.png`: Login with the green "Your password has been changed" banner
- [ ] `s1-app-elderly-home.png`: Elderly dashboard (SOS card + picture tiles with speaker buttons)
- [ ] `s1-app-caregiver-pending.png`: caregiver before approval → "Waiting for approval"
- [ ] `s1-app-caregiver-home.png`: the same caregiver after approval → caregiver dashboard
- [ ] `s1-app-family-home.png`: Family dashboard
- [ ] `s1-app-profile.png`: My Profile (elderly: username, medical notes, emergency contact)
- [ ] `s1-app-edit-profile.png`: Edit Profile form
- [ ] `s1-app-change-password.png`: Change Password with the green success banner
- [ ] `s1-app-admin-users.png`: Administrator Panel → Users tab (role filter chips)
- [ ] `s1-app-admin-pending.png`: Administrator Panel → Pending tab (Approve / Reject)
- [ ] `s1-app-admin-reject.png`: Reject dialog with a reason typed
- [ ] `s1-app-admin-user-detail.png`: User Details (Edit / Deactivate buttons)
- [ ] `s1-app-admin-deactivate.png`: Deactivate confirmation dialog
- [ ] `s1-app-notifications.png`: caregiver's Notifications showing "Account approved"

Code (Chapter 5, MVVM + Repository layers), paths under `android/app/src/main/java/com/eldera/app/`:
- [ ] `s1-and-structure.png`: Project view (Android mode) with `data`, `di`, `ui`, `util` expanded
- [ ] `s1-and-api.png`: `data/remote/ElderaApi.kt` lines 1–68 (Retrofit API interface)
- [ ] `s1-and-safecall.png`: `data/remote/ApiResult.kt` lines 1–68 (error handling + session end)
- [ ] `s1-and-repository.png`: `data/repository/AuthRepository.kt` lines 1–56 (Repository layer)
- [ ] `s1-and-viewmodel.png`: `ui/screens/auth/LoginViewModel.kt` lines 1–51 (ViewModel layer)
- [ ] `s1-and-screen.png`: `ui/screens/auth/LoginScreen.kt` lines 38–91 (View layer, Compose)
- [ ] `s1-and-forgot-vm.png`: `ui/screens/auth/ForgotPasswordViewModel.kt` lines 29–93 (two-step Forgot Password)
- [ ] `s1-and-di.png`: `di/AppContainer.kt` lines 1–58 (dependency injection, JWT interceptor)
- [ ] `s1-and-nav.png`: `ui/navigation/ElderaNavHost.kt` lines 29–80 (navigation by role)
- [ ] `s1-and-validators.png`: `util/Validators.kt` lines 1–99 (client-side validation; two screenshots if needed)
- [ ] `s1-and-tile.png`: `ui/components/Components.kt` lines 297–370 (`PictureTile`: pictures for users who cannot read + read-aloud)
- [ ] `s1-and-speaker.png`: `util/Speaker.kt` lines 1–65 (text-to-speech)

Testing:
- [ ] `s1-and-tests.png`: `./gradlew testDebugUnitTest`, then open `android/app/build/reports/tests/testDebugUnitTest/index.html` in a browser → "45 tests, 0 failures"
- [ ] `s1-and-test-code.png`: `android/app/src/test/java/com/eldera/app/data/repository/RepositoryApiTest.kt` lines 59–76 (login + JWT header test)

## Sprint 2: Care Services
- (filled in when Sprint 2 code is done; must include the recommendation engine scoring function)

## Sprint 3: Communication & Safety
- (filled in when Sprint 3 code is done)

## Sprint 4: Monitoring, Integration & Release
- (filled in when Sprint 4 code is done)

## Testing
- (black-box test evidence and UAT form results)
