# Screenshot checklist (for Chapter 5, SDD, STD, User Manual)

Save every file in `docs/screenshots/` with the file name given (PNG).
Code screenshots are real captures of VS Code on the student's PC (longer pieces of code are split into
`-1`, `-2`, `-3` parts of about 38 lines); terminal screenshots are real Windows PowerShell windows;
app screens were captured on the Android emulator.
Line numbers were checked against the code on 19 Nov 2026 (after CR-27). On 22 Nov 2026 (after CR-41) the 28 code screenshots whose
file had changed were taken again with the new line numbers given here; the others still match the code.

Tips for code screenshots: Android Studio / VS Code, **light theme**, font size ≥ 14, minimap hidden,
line numbers shown, at most ~45 lines per screenshot. App screenshots: emulator toolbar → camera button,
or the Running Devices panel → camera icon.

## Environment (Chapter 3 / 5)
- [x] `env-docker-mysql.png`: Docker Desktop → Containers, `eldera-mysql` running (green)
- [x] `env-android-studio.png`: Android Studio with the project open and the emulator showing the app
- [x] `env-backend-running.png`: terminal with `npm start`: "ELDERA API listening on http://localhost:3000 (database: connected)"

## Sprint 1: User Management

### Part 1: Database
- [x] `s1-db-tests.png`: Git Bash: `bash database/tests/run_db_tests.sh` → "Result: 34 passed, 0 failed"
- [x] `s1-db-schema-users.png`: `database/init/01_schema.sql` lines 11–58 (`CREATE TABLE users`, with `username` and unique phone)
- [x] `s1-db-schema-reset.png`: `01_schema.sql` lines 60–75 (`CREATE TABLE password_reset`, CR-26)
- [x] `s1-db-schema-request.png`: `01_schema.sql` lines 95–153 (`service_request` + `caregiver_recommendation`)
- [x] `s1-db-erd.png`: ERD v2 (13 tables, 23 relationships) exported from draw.io; editable source `docs/diagrams/ELDERA_ERD.drawio` (built from the live schema; MySQL Workbench 26 has no reverse-engineer tool)
- [x] `s1-db-users-table.png`: Workbench query `SELECT user_id, name, username, email, phone_number, user_type, LEFT(password_hash,20) FROM users;` (hashed passwords)

### Part 2: Backend
Code (Chapter 5, "Coding of System Main Functions"):
- [x] `s1-be-structure.png`: VS Code / Android Studio Explorer with `backend/src` fully expanded (layers: config, db, middleware, modules, repositories, utils)
- [x] `s1-be-auth-middleware.png`: `backend/src/middleware/auth.js` lines 1–48 (JWT authentication + RBAC `authorize`)
- [x] `s1-be-auth-service.png`: `backend/src/modules/auth/auth.service.js` lines 1–54 (unique checks, register, login by email/phone/username)
- [x] `s1-be-forgot-password.png`: `auth.service.js` lines 56–104 (6-digit code, hashing, expiry, attempts)
- [x] `s1-be-identifier.png`: `backend/src/repositories/userRepository.js` lines 32–52 (`findByIdentifier`: email / phone / username)
- [x] `s1-be-password.png`: `backend/src/utils/password.js` lines 1–22 (bcrypt + password policy)
- [x] `s1-be-register-schema.png`: `backend/src/modules/auth/auth.schemas.js` lines 1–51 (input validation, required fields)
- [x] `s1-be-admin-approval.png`: `backend/src/modules/admin/admin.service.js` lines 47–73 (deactivate + approve caregiver)
- [x] `s1-be-routes.png`: `backend/src/modules/admin/admin.routes.js` lines 1–47 (RBAC with `authorize('admin')`)

Testing (Chapter 5 testing section + STD):
- [x] `s1-be-tests.png`: terminal `cd backend` → `npm test` → "Tests: 116 passed, 116 total"
- [x] `s1-be-coverage.png`: terminal `npm run test:coverage` → coverage table
- [x] `s1-be-test-code.png`: `backend/tests/api/auth.test.js` lines 56–73 (parameterised invalid-input tests = EP/BVA evidence)
- [x] `s1-be-test-reset.png`: `backend/tests/api/loginAndReset.test.js` lines 120–155 (login with email / phone / username)

Running API (VS Code + REST Client, `backend/api-tests/sprint1.http`, click "Send Request"; Postman could not
send any request on this PC, and Thunder Client needs typing to import, so REST Client was used):
- [x] `s1-api-register.png`: 1. Register elderly user → 201 Created
- [x] `s1-api-register-invalid.png`: 3. Register with invalid data → 400 with the `details` list
- [x] `s1-api-login.png`: 4. Login admin → 200 with JWT
- [x] `s1-api-login-username.png`: 5. Login with username (CR-25) → 200 with JWT
- [x] `s1-api-forgot.png`: 6. Forgot password (CR-26) → 200, same answer for any account
- [x] `s1-api-forbidden.png`: 7. Elderly calls an admin endpoint → 403 Forbidden (RBAC)
- [x] `s1-api-approve.png`: 8. Admin approves caregiver → 200, "Caregiver approved"
- [x] `s1-be-health.png`: browser at http://localhost:3000/api/health (student takes it: Win + Shift + S)
- [x] `s1-be-dev-email.png`: backend terminal showing the "[DEV E-MAIL, not sent]" box with a reset code

### Part 3: Android app
App screens (Chapter 5 "Interfaces of System Main Functions" + User Manual):
- [x] `s1-app-icon.png`: phone home screen with the ELDERA icon
- [x] `s1-app-splash.png`: Splash screen
- [x] `s1-app-login.png`: Login screen (empty)
- [x] `s1-app-login-error.png`: wrong password → red "Incorrect login details or password"
- [x] `s1-app-register-role.png`: Create an account → "Who are you?" role cards
- [x] `s1-app-register-form.png`: Register as Elderly User form (health & emergency section visible)
- [x] `s1-app-register-errors.png`: Create Account with empty fields → red "… is required" messages
- [x] `s1-app-register-success.png`: back on Login with the green "Account created" banner
- [x] `s1-app-forgot-1.png`: Forgot Password step 1 (Send Code)
- [x] `s1-app-forgot-2.png`: Forgot Password step 2 (code + new password)
- [x] `s1-app-forgot-done.png`: Login with the green "Your password has been changed" banner
- [x] `s1-app-elderly-home.png`: Elderly dashboard (SOS card + picture tiles with speaker buttons)
- [x] `s1-app-caregiver-pending.png`: caregiver before approval → "Waiting for approval"
- [x] `s1-app-caregiver-home.png`: the same caregiver after approval → caregiver dashboard
- [x] `s1-app-family-home.png`: Family dashboard
- [x] `s1-app-profile.png`: My Profile (elderly: username, medical notes, emergency contact)
- [x] `s1-app-edit-profile.png`: Edit Profile form
- [x] `s1-app-change-password.png`: Change Password with the green success banner
- [x] `s1-app-admin-users.png`: Administrator Panel → Users tab (role filter chips)
- [x] `s1-app-admin-pending.png`: Administrator Panel → Pending tab (Approve / Reject)
- [x] `s1-app-admin-reject.png`: Reject dialog with a reason typed
- [x] `s1-app-admin-user-detail.png`: User Details (Edit / Deactivate buttons)
- [x] `s1-app-admin-deactivate.png`: Deactivate confirmation dialog
- [x] `s1-app-notifications.png`: caregiver's Notifications showing "Account approved"

Code (Chapter 5, MVVM + Repository layers), paths under `android/app/src/main/java/com/eldera/app/`:
- [x] `s1-and-structure.png`: Project view (Android mode) with `data`, `di`, `ui`, `util` expanded
- [x] `s1-and-api.png`: `data/remote/ElderaApi.kt` lines 1–68 (Retrofit API interface)
- [x] `s1-and-safecall.png`: `data/remote/ApiResult.kt` lines 1–68 (error handling + session end)
- [x] `s1-and-repository.png`: `data/repository/AuthRepository.kt` lines 1–58 (Repository layer)
- [x] `s1-and-viewmodel.png`: `ui/screens/auth/LoginViewModel.kt` lines 1–51 (ViewModel layer)
- [x] `s1-and-screen.png`: `ui/screens/auth/LoginScreen.kt` lines 42–106 (View layer, Compose)
- [x] `s1-and-forgot-vm.png`: `ui/screens/auth/ForgotPasswordViewModel.kt` lines 29–93 (two-step Forgot Password)
- [x] `s1-and-di.png`: `di/AppContainer.kt` lines 1–61 (dependency injection, JWT interceptor)
- [x] `s1-and-nav.png`: `ui/navigation/ElderaNavHost.kt` lines 59–113 (navigation by role)
- [x] `s1-and-validators.png`: `util/Validators.kt` lines 1–99 (client-side validation; two screenshots if needed)
- [x] `s1-and-tile.png`: `ui/components/DesignA.kt` lines 136–186 (`ActionRow`: dashboard row with a line icon, live subtitle and a speaker button, design A, CR-35)
- [x] `s1-and-speaker.png`: `util/Speaker.kt` lines 1–70 (text-to-speech)

Testing:
- [x] `s1-and-tests.png`: `./gradlew testDebugUnitTest`, then open `android/app/build/reports/tests/testDebugUnitTest/index.html` in a browser → "45 tests, 0 failures"
- [x] `s1-and-test-code.png`: `android/app/src/test/java/com/eldera/app/data/repository/RepositoryApiTest.kt` lines 61–78 (login + JWT header test)

## Sprint 2: Care Services
Line numbers checked against the code on 20 Nov 2026 (after the CR-29 fixes, commit 9ed5370). All taken on 20 Nov 2026.
Code screenshots: real VS Code captures (Abyss theme), about 34 lines per part (`-1`, `-2`, `-3`); the file is opened at a
line with VS Code's own `code -g file:line`, so the cursor line is highlighted in the middle of the screen.

### Part 1: Backend
Code (Chapter 5, "Coding of System Main Functions"):
- [x] `s2-be-recommendation.png`: `backend/src/modules/requests/recommendation.js` lines 1–66 (**recommendation engine**: constants, Haversine, weighted score, ranking; split into `-1`/`-2`)
- [x] `s2-be-candidates.png`: `backend/src/repositories/requestRepository.js` lines 67–91 (hard filters in SQL: approved, active, available, has location, no overlapping booking)
- [x] `s2-be-create-request.png`: `backend/src/modules/requests/requests.service.js` lines 96–133 (`recommend` + `createRequest`, UC005/UC007)
- [x] `s2-be-select.png`: `requests.service.js` lines 148–167 (`selectCaregiver`: the request is offered to one caregiver, CR-01)
- [x] `s2-be-forward.png`: `requests.service.js` lines 193–210 (`forward`: next caregiver of the Top-5, CR-02)
- [x] `s2-be-accept-decline.png`: `requests.service.js` lines 243–274 (accept, decline, 30-minute timeout)
- [x] `s2-be-progress.png`: `requests.service.js` lines 276–291 (`updateProgress`: start / complete, UC021)
- [x] `s2-be-timer.png`: `backend/src/server.js` lines 23–29 (offer-timeout job every minute)
- [x] `s2-be-schemas.png`: `backend/src/modules/requests/requests.schemas.js` lines 1–68 (validation of requests, time window, rating)
- [x] `s2-be-routes.png`: `backend/src/modules/requests/requests.routes.js` lines 1–84 (endpoints with RBAC)

Testing (Chapter 5 testing section + STD):
- [x] `s2-be-tests.png`: terminal `cd backend` → `npm test` → "Tests: 169 passed, 169 total"
- [x] `s2-be-coverage.png`: terminal `npx jest --runInBand --coverage --collectCoverageFrom=src/modules/requests/** --collectCoverageFrom=src/repositories/*.js` → all 169 tests + coverage of the Sprint 2 code only (the full table no longer fits on one screen; the full table is `s1-be-coverage.png`)
- [x] `s2-be-test-score.png`: `backend/tests/unit/recommendation.test.js` lines 23–52 (worked example 2 km, 4.5 stars, 8 years → 75; BVA on the 10 km radius)
- [x] `s2-be-test-forward.png`: `backend/tests/api/requests.test.js` lines 140–197 (accept, decline → next caregiver, 30-minute timeout)

Running API (VS Code + REST Client, `backend/api-tests/sprint2.http`, requests sent from top to bottom):
- [x] `s2-api-create-1.png` / `-2.png`: 2. Request a service → 201 with the ranked Top-5 and scores (part 2: the `request` object folded so the list shows)
- [x] `s2-api-create-invalid.png`: 3. Invalid request → 400 with the `details` list
- [x] `s2-api-no-caregiver.png`: 4. Erbil location → 201, empty list + "No caregivers are available…" (`request` folded)
- [x] `s2-api-offers.png`: 7. Caregiver's new requests → 200
- [x] `s2-api-decline.png`: 8. Decline → 200 (forwarded to the next caregiver)
- [x] `s2-api-accept.png`: 10. Accept → 200, status `assigned`
- [x] `s2-api-cancel-refused.png`: 12. Cancel after start → 409
- [x] `s2-api-rating.png`: 14. Rating → 200
- [x] `s2-api-forbidden.png`: 16. Caregiver creates a request → 403 (RBAC)

### Part 2: Android app
Code, paths under `android/app/src/main/java/com/eldera/app/`:
- [x] `s2-and-repository.png`: `data/repository/RequestRepository.kt` lines 1–82
- [x] `s2-and-location.png`: `util/LocationProvider.kt` lines 1–54 (GPS without Google Play services)
- [x] `s2-and-new-request-vm.png`: `ui/screens/requests/RequestViewModels.kt` lines 78–175 (time rules, validation, spoken summary, submit)
- [x] `s2-and-new-request-screen.png`: `ui/screens/requests/RequestScreens.kt` lines 247–296 (voice input, square choice tiles with line icons, CR-36)
- [x] `s2-and-recommendation-card.png`: `RequestScreens.kt` lines 485–531 (caregiver card + Listen)
- [x] `s2-and-voice.png`: `util/VoiceInput.kt` lines 1–49 (voice typing, CR-29)
- [x] `s2-and-nav-speech.png`: `ui/navigation/ElderaNavHost.kt` lines 80–92 (speech stops when the page changes)

Testing:
- [x] `s2-and-tests.png`: `./gradlew testDebugUnitTest` → test report in the browser, "61 tests, 0 failures"
- [x] `s2-and-test-code.png`: `android/app/src/test/java/com/eldera/app/ui/screens/requests/RequestViewModelsTest.kt` lines 40–88

App screens (Chapter 5 "Interfaces" + User Manual):
- [x] `s2-app-elderly-home.png`: elderly dashboard (Request Service, Companionship, My Requests tiles)
- [x] `s2-app-request-form.png`: Request Service form, top (4 picture tiles + speaker buttons)
- [x] `s2-app-request-filled.png`: the form filled in (Home cleaning, Tomorrow, 9:00, 1 hour)
- [x] `s2-app-request-errors.png`: Find a caregiver on an empty form → red messages
- [x] `s2-app-request-where.png`: 4. Where? + 5. Notes with the microphone buttons
- [x] `s2-app-voice-google.png`: Google "Speak now" screen opened from the microphone
- [x] `s2-app-summary.png`: "Is this right?" dialog
- [x] `s2-app-companionship.png`: Companionship form (activity pictures + Something else)
- [x] `s2-app-recommendations.png`: Recommended caregivers (Top-5, Best match, scores, Listen)
- [x] `s2-app-no-caregiver.png`: no caregiver nearby (hourglass + Search again / Cancel this request)
- [x] `s2-app-request-waiting.png`: Request details, "Waiting for caregiver"
- [x] `s2-app-caregiver-offers.png`: caregiver New Requests list
- [x] `s2-app-caregiver-offer-detail.png`: offer details with distance, answer-by time, Accept / Decline
- [x] `s2-app-forwarded.png`: elderly Notifications, "Request forwarded"
- [x] `s2-app-accepted.png`: caregiver after Accept (green banner, elderly phone number)
- [x] `s2-app-my-requests.png`: elderly My Requests with statuses
- [x] `s2-app-in-progress.png`: caregiver request details, "In progress" + Complete service
- [x] `s2-app-completed.png`: elderly request "Completed" + Rate the caregiver
- [x] `s2-app-rating.png`: Rating dialog (5 stars + comment)
- [x] `s2-app-rated.png`: request details with "Your rating ★★★★★"
- [x] `s2-app-cancelled.png`: cancelled request
- [x] `s2-app-availability.png`: caregiver Availability switch (on, green banner)

## Sprint 3: Communication & Safety
Line numbers checked against the code on 20 Nov 2026 (commit 3971370). Code captures as in Sprint 2 (VS Code, Abyss, ~34 lines per part).

### Part 1: Backend
Code:
- [x] `s3-be-notifier.png`: `backend/src/notifications/notifier.js` lines 1–28 (one notification: stored + Socket.IO + FCM, CR-11)
- [x] `s3-be-push.png`: `backend/src/notifications/push.js` lines 1–60 (FCM data messages, dead tokens removed)
- [x] `s3-be-socket.png`: `backend/src/realtime/socket.js` lines 1–50 (Socket.IO with JWT, `chat:send` with acknowledgement)
- [x] `s3-be-sos-recipients.png`: `backend/src/modules/sos/sos.service.js` lines 1–37 (SOS recipients: current caregivers, family, caregivers within 10 km)
- [x] `s3-be-sos-raise.png`: `sos.service.js` lines 74–133 (raise once, cancel AF2, resolve)
- [x] `s3-be-med-access.png`: `backend/src/modules/medications/medications.service.js` lines 13–29 (who may manage medicines, CR-07)
- [x] `s3-be-med-log.png`: `medications.service.js` lines 85–105 (dose log, missed dose → family)
- [x] `s3-be-med-savelog.png`: `backend/src/repositories/medicationRepository.js` lines 89–107 (safe to send twice, "taken" wins)
- [x] `s3-be-chat-contacts.png`: `backend/src/repositories/chatRepository.js` lines 1–59 (CR-09 contact rules in SQL)
- [x] `s3-be-chat-send.png`: `backend/src/modules/chat/chat.service.js` lines 25–58 (send: store, live to both sides, notification)

Testing:
- [x] `s3-be-tests.png`: terminal `npm test` → "Tests: 204 passed, 204 total"
- [x] `s3-be-coverage.png`: coverage of the Sprint 3 code (notifications, realtime, sos, medications, chat, their repositories)
- [x] `s3-be-startup.png`: backend start-up showing "Socket.IO on the same port; FCM push: on" (`$env:PORT=3001; node src/server.js`, because the running backend already uses port 3000)
- [x] `s3-be-test-sos.png`: `backend/tests/api/sos.test.js` lines 11–64 (who is told; pressing twice)
- [x] `s3-be-test-missed.png`: `backend/tests/api/medications.test.js` lines 83–115 (missed → family told once; taken wins)
- [x] `s3-be-test-socket.png`: `backend/tests/api/chat.test.js` lines 80–127 (real-time delivery over Socket.IO)

Running API (VS Code + REST Client, `backend/api-tests/sprint3.http`, from top to bottom):
- [x] `s3-api-sos.png`: 3. SOS → 201 with `recipients` and their reasons
- [x] `s3-api-sos-again.png`: 4. SOS again → 200, `alreadyActive: true`
- [x] `s3-api-sos-forbidden.png`: 6. Elderly resolves own alert → 403
- [x] `s3-api-med-add.png`: 8. Family adds a medicine → 201, times sorted
- [x] `s3-api-med-invalid.png`: 9. Invalid medicine → 400 with `details`
- [x] `s3-api-med-missed.png`: 11. Missed dose → 200
- [x] `s3-api-chat-contacts.png`: 13. Family chat contacts (CR-09) → 200
- [x] `s3-api-chat-send.png`: 14. Family writes to the elderly user → 201
- [x] `s3-api-notifications.png`: 17. Family notifications (SOS, missed medicine) → 200

### Part 2: Android app
Code, paths under `android/app/src/main/java/com/eldera/app/`:
- [x] `s3-and-realtime.png`: `realtime/RealtimeClient.kt` lines 38–118 (Socket.IO client, events, `sendChat` with timeout)
- [x] `s3-and-reminder-scheduler.png`: `reminders/Reminders.kt` lines 96–176 (exact alarms: daily, repeat, "no answer" check)
- [x] `s3-and-reminder-actions.png`: `reminders/Reminders.kt` lines 178–250 (ring, taken, snooze, missed, offline queue)
- [x] `s3-and-reminder-activity.png`: `reminders/ReminderActivity.kt` lines 48–110 (full-screen reminder over the lock screen, read aloud)
- [x] `s3-and-notification.png`: `notify/NotificationHelper.kt` lines 79–115 (one look for Socket.IO and FCM notifications)
- [x] `s3-and-push.png`: `notify/Push.kt` lines 1–70 (FCM token and messaging service)
- [x] `s3-and-container.png`: `di/AppContainer.kt` lines 100–153 (connect with the session, live notifications, reminders sync)
- [x] `s3-and-sos-vm.png`: `ui/screens/care/CareViewModels.kt` lines 53–112 (hold screen preview, SOS once, SMS when there is no internet, CR-36/CR-40)
- [x] `s3-and-today.png`: `CareViewModels.kt` lines 316–340 (today's doses: taken, missed, now, later, earlier)
- [x] `s3-and-chat-vm.png`: `CareViewModels.kt` lines 441–507 (live messages, REST fallback)

Testing:
- [x] `s3-and-tests.png`: Android test report in the browser, "74 tests, 0 failures"
- [x] `s3-and-test-code-sos.png` / `s3-and-test-code-chat.png`: `android/app/src/test/java/com/eldera/app/ui/screens/care/CareViewModelsTest.kt` lines 31–67 (SOS) and 243–281 (chat)

App screens (Chapter 5 "Interfaces" + User Manual):
- [x] `s3-app-sos-confirm.png`: red "Emergency SOS" hold screen (hold 3 s, live location, who will be told; replaces the "Do you need help?" dialog, CR-36)
- [x] `s3-app-sos-sent.png`: "SOS Alert Sent!" status page (location, time, notified contacts, Cancel Alert)
- [x] `s3-app-sos-banner-elderly.png`: elderly dashboard with "Your emergency alert is on"
- [x] `s3-app-sos-banner-family.png`: family dashboard with "Zahra Ahmed needs help!" and the bell badge
- [x] `s3-app-sos-alert.png`: helper's Emergency alert screen (call, map, mark as handled)
- [x] `s3-app-sos-handled.png`: "Handled by …"
- [x] `s3-app-sos-cancelled.png`: elderly "Your alert was cancelled"
- [x] `s3-app-sos-push.png`: SOS notification on the phone while the app process was not running (FCM woke the app); taken after the emulator's push connection was restored
- [x] `s3-app-med-empty.png`: My Medicines, empty
- [x] `s3-app-med-form.png`: Add a medicine (picture times selected)
- [x] `s3-app-med-time.png`: Other time picker
- [x] `s3-app-med-list.png`: My Medicines with Today (Taken / Missed / Later)
- [x] `s3-app-med-notification.png`: reminder notification with Taken / Snooze
- [x] `s3-app-med-fullscreen.png`: full-screen reminder over the lock screen
- [x] `s3-app-med-missed-family.png`: family notifications with "Missed medicine"
- [x] `s3-app-caregiver-request.png`: caregiver request details with "Message" and "Medicines of …"
- [x] `s3-app-caregiver-meds.png`: Medicines of Zahra seen by the caregiver (with the last 7 days)
- [x] `s3-app-chat-contacts.png`: Chat contacts with unread badge
- [x] `s3-app-chat-elderly.png`: elderly conversation (quick replies, speaker buttons, Seen)
- [x] `s3-app-chat-family.png`: family conversation
- [x] `s3-app-chat-push.png`: new-message notification
- [x] `s3-app-notifications.png`: Notifications list (SOS, medicine, chat)

## Sprint 4: Monitoring, Integration & Release
Line numbers checked against the code on 20 Nov 2026 (commit d9fae2e). Same capture rules as Sprint 3.

### Part 1: Backend
- [x] `s4-be-link-request.png`: `backend/src/modules/family/family.service.js` lines 36–93 (UC018 request, UC024 answer, remove)
- [x] `s4-be-overview.png`: `family.service.js` lines 104–161 (UC008 updates of the last 14 days and the summary, with mood, wellbeing and health)
- [x] `s4-be-monitoring.png`: `backend/src/repositories/monitoringRepository.js` lines 60–94 (UC020 filters, paging, counts per status)
- [x] `s4-be-admin-route.png`: `backend/src/modules/admin/admin.routes.js` lines 56–70 (UC020 endpoint)
- [x] `s4-be-tests.png`: terminal `npm test` → "Tests: 261 passed, 261 total"
- [x] `s4-be-test-code.png`: `backend/tests/api/family.test.js` lines 11–60 (link request, waiting, accept)

### Part 2: Android
- [x] `s4-and-links-vm.png`: `android/app/src/main/java/com/eldera/app/ui/screens/family/FamilyViewModels.kt` lines 44–108 (UC018 / UC024)
- [x] `s4-and-dashboard.png`: `ui/screens/family/FamilyScreens.kt` lines 295–360 (UC008 dashboard)
- [x] `s4-and-tests.png`: Android test report in the browser, "86 tests, 0 failures"
- [x] `s4-and-test-code.png`: `android/app/src/test/java/com/eldera/app/ui/screens/family/FamilyViewModelsTest.kt` lines 69–120
- [x] `s4-apk.png`: terminal showing `dist/ELDERA-1.0.4.apk`, its version (aapt) and signature (apksigner)

### Part 3: App screens
- [x] `s4-app-family-home-empty.png`: new family member's dashboard, "No elderly relative linked yet" + Link now
- [x] `s4-app-link-form.png`: Link Elderly form (identifier + relationship chips)
- [x] `s4-app-link-errors.png`: empty form → red messages / not found message
- [x] `s4-app-link-waiting.png`: "Request sent…" and the relative "Waiting for their answer"
- [x] `s4-app-link-request.png`: elderly My Family with "Yes, accept" / "No, decline"
- [x] `s4-app-my-family.png`: elderly My Family after accepting (Call, Message, Remove)
- [x] `s4-app-family-home.png`: family dashboard with the linked relative card
- [x] `s4-app-family-dashboard.png`: UC008 dashboard (medicines today, next care visit, last 14 days)
- [x] `s4-app-request-readonly.png`: request details opened from the dashboard, no buttons
- [x] `s4-app-admin-requests.png`: Administrator Panel → Requests (status chips with counts)
- [x] `s4-app-admin-filter.png`: Requests filtered by one status / search
- [x] `s4-app-admin-request.png`: request details for the admin, read only

## Redesign and new features (CR-33 to CR-46)
App screens (the Sprint 1–3 app shots above were all retaken on 22 Nov 2026 in the final look, with APK 1.0.4 on the
online server):
- [x] `cr39-app-wellbeing.png`: family view of Zahra, "Wellbeing" card (level, score, reasons, a bar per factor)
- [x] `cr41-app-family-health.png`: family view, "Health readings" card (latest blood pressure and sugar)
- [x] `cr41-app-my-health.png`: elderly "My Health" (latest readings with Normal/High/Low)
- [x] `cr41-app-chart.png`: 30-day blood pressure chart (limits dashed, out-of-range points red)
- [x] `cr41-app-add-reading.png`: "Add blood sugar" form (before eating / after a meal / other time)
- [x] `cr40-app-offline-sms.png`: SOS with no internet, "Text message sent" to the emergency contact

Code:
- [x] `cr39-be-wellbeing-model.png`: `backend/src/modules/wellbeing/wellbeing.model.js` lines 1–66 (explainable risk score: weights, levels, reasons)
- [x] `cr39-be-wellbeing-alerts.png`: `wellbeing.service.js` lines 80–136 (family alert once a day, "no news" alert, background job)
- [x] `cr40-and-offline-sms.png`: `android/app/src/main/java/com/eldera/app/util/EmergencySms.kt` lines 22–60 (SMS when there is no internet)
- [x] `cr41-be-health.png`: `backend/src/modules/health/health.service.js` lines 1–50 (ranges low / normal / high, family alert)

## Testing
- (black-box test evidence and UAT form results)
