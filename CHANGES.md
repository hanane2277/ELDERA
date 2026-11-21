# ELDERA — Design Refinements (PSM 1 → PSM 2)

This file records every change made to the PSM 1 (FYP1) design during PSM 2 implementation.
Use it when writing Chapter 5 (Implementation) / Chapter 6 (Conclusion) and when updating the
SRS / SDD / STD with the `templates_FYP2` templates.

Each entry: **ID · what PSM 1 said · what PSM 2 does · why · documents to update**.

Use case IDs refer to the PSM 1 thesis (UC001–UC020). New use cases start at UC021.

---

## A. New use cases

| ID | Name | Actor(s) | Reason |
|---|---|---|---|
| UC021 | Update Service Progress | Caregiver | PSM 1 state machine had `InProgress` / `Completed` but no use case moved a request into them. Caregiver now taps **Start Service** and **Complete Service**. |
| UC022 | Rate Caregiver | Elderly User | `rating` was used by the AI recommendation but nothing ever set it. After a request is `completed` the elderly user gives 1–5 stars + optional comment. |
| UC023 | Manage Medication | Elderly User, Family Member (approved link), Caregiver (with an active request for that elderly user) | PSM 1 only had *Receive* Medication Reminder; no one could create the schedule. |
| UC024 | Respond to Link Request | Elderly User | Family linking now needs the elderly user's approval (privacy). |

---

## B. Changes to existing use cases

### CR-01 · Service request lifecycle (UC005, UC006, UC009, UC012, UC013, State Machine)
- **PSM 1:** DB enum `pending/assigned/completed/cancelled`; state machine had `Pending/Recommended/Assigned/InProgress/Completed/Cancelled` — inconsistent.
- **PSM 2:** one lifecycle used everywhere:
  `pending → recommended → assigned → in_progress → completed`, plus `cancelled`.
  - `pending` — request saved, no caregiver offered yet (or every offered caregiver declined).
  - `recommended` — offered to one caregiver, waiting for accept/decline.
  - `assigned` — caregiver accepted.
  - `in_progress` / `completed` — set by the caregiver (UC021).
- **Fixes TC004_01 / TC005_01:** selecting a caregiver sets `recommended`, not `assigned`; it becomes `assigned` only after the caregiver accepts (as UC005 already said).
- **Docs:** SRS state diagram, ERD enum, data dictionary, STD TC004/TC005/TC008.

### CR-02 · Caregiver declines (UC009, UC005 AF1)
- **PSM 1:** UC009 said "back to Pending + new recommendation"; TC008_02 said "reassigned to next ranked caregiver". Contradictory.
- **PSM 2:** **automatic forwarding** to the next caregiver in the stored Top-5 list.
  - Also forwarded automatically if the caregiver does **not respond within 30 minutes**.
  - Elderly user gets a notification each time ("Sarah is unavailable, we sent your request to Michael").
  - If all 5 decline / time out → status returns to `pending` and the elderly user is told "No caregiver available, please try again later".
- **Why automatic:** elderly users should not have to repeat the selection (usability NFR: few taps); the ranked list already exists in `caregiver_recommendation`.
- **Docs:** UC009 AF1, UC005 AF1, TC008_02, sequence/activity diagrams SD008/AD009.

### CR-03 · Cancelling a request (UC013)
- **PSM 1:** UC013 EF1 "assigned requests cannot be cancelled", but the state machine allowed `Assigned → Cancelled`.
- **PSM 2:** cancel is allowed while status is `pending`, `recommended` or `assigned`. Not allowed once `in_progress` or `completed` ("cannot cancel" message). If a caregiver was assigned/offered, they are notified.
- **Why:** an elderly user's plans change; blocking cancel after acceptance would leave a caregiver travelling for nothing. Once service has started, cancellation no longer makes sense.
- **Docs:** UC013 EF1, TC012_02, state diagram (already correct).

### CR-04 · Rule-based AI recommendation (UC007, SDD Algorithm Viewpoint, TC006)
- **PSM 1:** weights Availability 30 % / Proximity 30 % / Rating 25 % / Experience 15 %, while availability was *also* a filter (so it never changed the ranking). Proximity used a text `location` field.
- **PSM 2:**
  1. **Filter** (hard rules): role = caregiver, `approval_status = approved`, `is_active`, `is_available = true`, distance ≤ **10 km** (Haversine on GPS lat/lng), and no other `assigned`/`in_progress` request overlapping the requested time.
  2. **Score** (availability removed, remaining weights re-normalised to 100 %):

     | Criterion | PSM 1 weight | PSM 2 weight | Normalised value (0–1) |
     |---|---|---|---|
     | Proximity | 30 % | **42.86 %** (30/70) | `1 − distance_km / 10` |
     | Rating | 25 % | **35.71 %** (25/70) | `avg_rating / 5` (no ratings yet → 3/5 = 0.6, neutral) |
     | Experience | 15 % | **21.43 %** (15/70) | `min(years, 20) / 20` |

     `score = round(100 × Σ weight × value)` → shown as "Score 0–100" on the recommendation screen.
  3. **Rank** descending; ties broken by higher rating, then shorter distance.
  4. Return **Top-5**; store all 5 in `caregiver_recommendation` with rank (used for automatic forwarding, CR-02).
- `specialization` is shown on the caregiver card but not scored (kept out of scope).
- **Docs:** Chapter 2 §2.5.4, SDD algorithm table, TC006 (recalculate expected ranks with new formula), EP/BVA on distance (0, 9.99, 10, 10.01 km).

### CR-05 · Location (UC003, UC005, UC007)
- **PSM 1:** `location VARCHAR(255)` only.
- **PSM 2:** `latitude DECIMAL(9,6)`, `longitude DECIMAL(9,6)` on user (caregivers update theirs from the phone GPS), on service requests and on SOS alerts; text `address` kept for display.

### CR-06 · Emergency SOS (UC003, TC002)
- Trigger with a **confirmation dialog** (as UC003) — the "press and hold 3 seconds" in STD TC002 is removed.
- **Cancel SOS** added as UC003 AF2 → status enum is now `active / resolved / cancelled`.
- **Recipients (confirmed by student, 18 Nov 2026):** (1) caregivers currently `assigned`/`in_progress` for that elderly user, (2) approved, available caregivers within 10 km, (3) all approved linked family members. Each gets an FCM push and an in-app notification.
- If nobody can be notified, the elderly user sees a warning with the suggestion to call emergency services (replaces the contradictory AF1/EF2).
- **Docs:** UC003, TC002_01/02, SD002, AD003, data dictionary.

### CR-07 · Medication reminders (UC004, new UC023, TC003)
- **Who adds medicines:** elderly user, approved linked family member, or a caregiver with an active request for that elderly user.
- **Schedule:** a medicine has one or more **times of day**, repeated **daily** (e.g. 08:00, 14:00, 20:00).
- **Reminders are local** (Android `AlarmManager`) so they work even without internet; **acknowledgements are saved on the server** (synced when online).
- Reminder popup has **Mark as Taken** and **Snooze 15 min**. If ignored, it repeats automatically after **15 min**. If the second reminder is also ignored → logged as `missed` and linked family members are notified (UC004 EF1).
- Note: this slightly relaxes the PSM 1 NFR "no offline functionality" (reminders fire offline; everything else still needs internet).
- **Docs:** UC004 flows, new UC023 description + diagrams, TC003_01/02, ERD.

### CR-08 · Family linking (UC018, new UC024)
- **PSM 1:** linking was immediate (anyone knowing an email could monitor an elderly user); DB had a single `linkedElderlyID` while the class diagram said 1..*.
- **PSM 2:** family member sends a link request (elderly email) → elderly user **approves or rejects** (UC024). Many-to-many: one family member can link to several elderly users and an elderly user can have several family members.
- **Docs:** UC018, TC016, ERD, class diagram.

### CR-09 · Chat (UC011)
- Real-time via **Socket.IO** (messages also saved in MySQL; history loaded via REST).
- **Contacts rule:** elderly ↔ approved linked family; elderly ↔ caregivers who have (or had) an assigned request with them; family ↔ those same caregivers. Admin has no chat.

### CR-10 · Accounts, roles and admin (UC001, UC002, UC010, UC019)
- Registration offers only **Elderly User / Caregiver / Family Member**. **Admin accounts are seeded** in the database (no public admin sign-up — security).
- Login with **email + password**; password policy ≥ 8 characters with at least one letter and one digit; Confirm Password field on registration.
- After successful registration the user returns to the **Login** screen (UC001) — TC001_01 corrected.
- Caregiver approval: boolean `isApproved` → `approval_status ENUM(pending, approved, rejected)` (a boolean could not represent "rejected"). A pending caregiver can log in but only sees a "waiting for approval" screen.
- Admin "delete user" = **deactivate** (`is_active = false`, soft delete) — column added.

### CR-11 · Notifications (UC017)
- Firebase Cloud Messaging; device tokens stored in a `device_token` table (one user may have several devices).
- Every notification is also stored in `notification` so the in-app list works even if a push was missed.

### CR-16 · Backend implementation decisions (Sprint 1)
- **Layered backend:** `routes → (validation middleware) → service → repository → MySQL`. PSM 1 only said "controllers". Each layer has one job, so every layer can be explained (and screenshotted) separately in Chapter 5.
- **Input validation library:** `zod` v4 schemas for every request. `details` lists every invalid field so the app can show the message under the right text box.
- **Uniform error format** `{ error: { code, message, details } }` with stable codes (see `backend/API.md`).
- **JWT:** HS256, valid **7 days** (elderly users should not have to log in every day). The token holds only the user id and role. On every request the user is reloaded from the database, so a **deactivated account is locked out immediately** even if its token has not expired.
- **Password hashing:** bcrypt, cost 12, plus the password policy from CR-10. Maximum 72 characters, because bcrypt ignores anything beyond 72 bytes.
- **Login security:** the same message ("Invalid email or password") for an unknown email and for a wrong password, so attackers cannot discover registered emails. Max **10 login attempts per IP per 15 minutes** (HTTP 429).
- **Security headers** with `helmet`; JSON body limited to 100 KB; all SQL is parameterised (prevents SQL injection).
- **Profile (UC014):** a user **cannot change their own email or role** (email is the login identifier). An admin can correct an email (UC010). A **Change Password** function was added to UC014; PSM 1 had none.
- **RBAC on data, not only on endpoints:** each role can only set its own fields. A caregiver cannot store medical notes; an elderly user cannot set experience years.
- **Admin (UC010):** admins manage elderly / caregiver / family accounts but **cannot edit or deactivate other admins**. "Delete" = deactivate (soft delete), and re-activation is possible.
- **Approve caregiver (UC019):** an optional rejection **reason** is sent to the caregiver. Repeating the same decision returns 409. The approval/rejection is stored as an in-app notification; FCM push is added in Sprint 3 (CR-11).
- **Pending caregivers can log in** and only see a "waiting for approval" screen (CR-10). A `requireApprovedCaregiver` middleware is ready for the Sprint 2 caregiver features.
- **Automated tests** use a separate `eldera_test` database that is built from the same SQL files as Docker, so tests never touch the development data.

### CR-17 · Android ↔ backend connection during development
- **PSM 1:** not specified (HTTPS everywhere).
- **Found during testing (18 Nov 2026):** on Android 17 (API 37) the app could not open a connection to `10.0.2.2` (the emulator's alias for the PC), while the same address worked from the emulator shell. Apps targeting API 37 are restricted from reaching local-network addresses.
- **PSM 2:** the debug app talks to `http://127.0.0.1:3000/api/` and the device port is forwarded to the PC with `adb reverse tcp:3000 tcp:3000`. A Gradle task (`adbReverse`) runs this automatically before every debug build, also from Android Studio's Run button. This works for the emulator **and** for a phone connected by USB. The address can be overridden with `API_BASE_URL` in `android/local.properties`.
- Cleartext HTTP is allowed **only in debug builds** (`src/debug/res/xml/network_security_config.xml`); release builds are HTTPS-only.

### CR-18 · Android app architecture (Sprint 1)
- **Single activity + Jetpack Compose + Navigation Compose** with type-safe routes; **MVVM** (one ViewModel per screen exposing a `StateFlow` UI state) and the **Repository** pattern (`AuthRepository`, `ProfileRepository`, `AdminRepository`) over Retrofit.
- **Manual dependency injection** (`AppContainer`) instead of a DI framework: fewer libraries, easier to explain.
- **Session:** the JWT is stored with DataStore; on start the Splash screen validates it with `GET /auth/me` and goes straight to the role's dashboard (the user stays logged in for 7 days). If the server answers 401 / account deactivated, the app logs out automatically and shows the reason on the Login screen.
- **Client-side validation mirrors the backend rules** (instant feedback); server field errors are shown under the matching text field.
- **Senior-friendly UI rules implemented:** no text smaller than 16 sp, buttons at least 56 dp high, high-contrast blue/white, SOS always first on the elderly dashboard, Show/Hide button on password fields, confirmation dialogs for logout / deactivate / reject.
- **Registration is two steps:** choose role (big cards) → form showing only that role's fields.
- Dashboard tiles of features from later sprints open a "coming in the next version" dialog instead of doing nothing.
- **Admin panel:** Users tab (search, role filter, paging) and Pending tab (approve / reject with reason). Both reload automatically whenever the screen is shown again.

### CR-19 · Improvements from the student's manual test (19 Nov 2026)
All 48 manual test steps of `docs/testing/SPRINT1_TEST_GUIDE.md` passed. Two usability issues were observed and fixed:
1. **Error banner out of view** — after a failed "Create Account / Save / Change Password", the red banner stayed at the top while the user was at the bottom of the form. Forms now scroll back to the top automatically after every failed attempt.
2. **Hidden spaces in passwords** — a leading space in *Confirm new password* produced "Passwords do not match" although both values looked identical. Now: (a) a password may not start or end with a space ("Password cannot start or end with a space"), enforced in the app **and** the backend; (b) when the two values differ only by such a space the app says "Remove the extra space at the start or end".
- Tests added: backend 78 → 81, Android 29 → 30.

### CR-20 · App icon: illustration of the student's grandmother (19 Nov 2026)
- **PSM 1:** generic icon (white heart + red cross).
- **PSM 2:** ELDERA was inspired by the student's grandmother. Her photo was turned into a line-art illustration with Google Gemini (`docs/branding/eldera_icon_art.webp`); the whole circular picture is used as the **adaptive launcher icon** (option "J": picture inside the 66 dp safe circle on a white background, so no phone mask ever cuts it). Generated in all densities by `docs/branding/make_icon.py`.
- Design note: options that zoomed in on the grandmother were also evaluated (clearer at tiny sizes); the student chose the complete picture.
- To mention in the thesis (Acknowledgement / Appendix 1): the illustration was created with an AI image tool from a family photo.

- **Also on the Splash and Login screens** (instead of the white heart): the full illustration in a white circle (`ElderaPortrait` component, `res/drawable-nodpi/eldera_art.png`, generated by the same script).

### CR-21 · Warm, calming visual theme instead of "blue and white" (19 Nov 2026)
- **PSM 1:** SDD §6 "blue and white colour scheme".
- **Student review of Sprint 1:** the interface felt cold, dry and lifeless for elderly users; the app should feel warm and calming with soft, warm colours.
- **PSM 2:** three warm palettes derived from the ELDERA illustration were implemented and compared on the emulator (`docs/branding/palette_options.png`):
  A · Clay & Cream, B · Plum & Peach, **C · Sage & Honey (chosen)**. Palette A was not recommended because its red-brown header reduced how much the red SOS card stands out.
- Implemented in `ui/theme/Theme.kt` as an `ElderaPalette` (any palette can be switched with one line):
  - warm cream background (`#FAF7EE`) instead of pure white; soft sage cards (`#EEF0E3`)
  - sage-green primary (`#4A6A4D`) with a gentle gradient header; honey accent (`#E3B26A`)
  - every dashboard tile has its own soft colour (terracotta, sage, lavender, honey, teal, rose)
  - today's date under the greeting (helps orientation)
- **Accessibility kept:** every text/background pair checked against WCAG 2.1 AA (≥ 4.5:1); status colours (SOS red, success green, warning amber) are identical in all palettes so their meaning never changes.

### CR-22 · Picture tiles for users who cannot read + calmer, low-intensity colours (19 Nov 2026)
- **Student requirement:** some elderly users cannot read, so every action must be understood from its picture alone; the colours were too strong and tiring for the eyes — they should be much paler, "glass-like" and low in intensity.
- **Iteration 1 (rejected by the student):** solid coloured tiles with Material Symbols icons — the icons were too abstract and the colours too strong.
- **Iteration 2 (accepted):**
  - Each tile shows **familiar 3D pictures** (Microsoft Fluent Emoji, MIT licence — `docs/branding/THIRD_PARTY_NOTICES.md`), with an optional small "badge" picture that completes the meaning:
    Request Service = carer + house · Companionship = elderly woman + young woman + cup of tea · Medication = pill + alarm clock · Chat = telephone + speech bubble · My Requests = clipboard + tick · My Profile = elderly woman · SOS card = red SOS button.
    Caregiver and family dashboards use the same approach (e.g. Monitoring = beating heart + stethoscope).
  - **Glass tiles:** very pale pastel tints (peach, mint, lilac, butter, aqua, rose) with a white sheen and a white rim.
  - **Pastel header and top bars** with dark green text (contrast ≥ 7:1) instead of a strong green background; light status bar.
  - The SOS card intentionally stays strong red: it must always be the most visible element in an emergency.
  - New `IllustratedLoading` component (picture + reassuring sentence) instead of a bare spinner; to be used for the Sprint 2 caregiver search.
- Screenshot: `docs/branding/dashboard_picture_tiles.png`.

### CR-23 · Read-aloud (text-to-speech) for users who cannot read (19 Nov 2026)
- **Student requirement:** pictures alone may still be unclear, so each tile should also be able to *say* what it does.
- **Design:**
  - Every picture tile has a **speaker button** (top-left, 48 dp, label "Read aloud") and also reacts to a **long press** (with a short vibration). Both read a short, plain sentence, e.g. Request Service → "Request a service. A caregiver comes to help you at home."
  - A long press on the **SOS card** reads "Emergency alert. Press here to call for help." A normal tap still opens the SOS confirmation, so reading aloud never triggers an alert.
  - Uses Android's built-in `TextToSpeech` engine (English, US voice, speech rate 0.85 so it is a little slower). It works offline, needs no new permission and costs nothing. One shared engine for the whole app (`util/Speaker.kt`, provided through `LocalSpeaker`).
  - Android 11+ requires a `<queries>` entry for the `TTS_SERVICE` action in the manifest so the app can find the engine.
  - If the phone has no English voice, the button simply does nothing (logged); the app never crashes.
  - The app does **not** change the phone's volume by itself; the user keeps control (decided by the student).
- Main pictures were made slightly smaller so the speaker button never covers them.
- Verification: on the Android 17 emulator the Google TTS engine received the synthesis requests and the audio track played (≈4 s); the student heard the speech.

### CR-24 · New app picture: elderly woman by the window (19 Nov 2026)
- **Student decision:** replace the portrait from CR-20 with a new illustration (created with Google Gemini): a calm line drawing of an elderly woman in a wheelchair looking out of a window, with a thread ending in a heart reaching towards her — care that reaches the elderly person at home.
- Used everywhere the old picture was: launcher icon (adaptive icon, whole circle inside the 66 dp safe zone on white), the system splash, and the app's Splash and Login screens (`drawable-nodpi/eldera_art.png`).
- Source file: `docs/branding/eldera_icon_art_window.png`; all sizes are regenerated by `docs/branding/make_icon.py`. The old portrait stays in `docs/branding/` for the history of the design.

### CR-25 · Log in with email, phone number or username (UC001, UC002) (19 Nov 2026)
- **Student requirement:** many elderly users do not remember (or do not have) an e-mail address, so login must also work with a phone number or a username.
- **Design:**
  - New required, unique field **username** (3–30 characters: letters, digits, "." or "_", starting with a letter; stored lower-case). Starting with a letter means a username can never be mistaken for a phone number, and it can never contain "@", so it can never be mistaken for an e-mail.
  - **Phone number is now unique** (one account per number), so it can identify the account.
  - The login field is called "Email, phone or username". The server decides which one it is: contains "@" → e-mail; only digits (spaces/dashes ignored, optional "+") → phone; otherwise → username. Case does not matter.
  - The error message is the same for every wrong case ("Incorrect login details or password") so nobody can find out which accounts exist.
  - New conflict codes `USERNAME_TAKEN` and `PHONE_TAKEN` (shown under the matching field). The username is shown on the profile; the user cannot change it (like the e-mail), the admin can.
  - Older app versions that still send `{ email, password }` keep working.
- Existing accounts got a username from their e-mail (e.g. `margaret@email.com` → `margaret28`) by `database/migrations/001_username_phone_login_password_reset.sql`; the admin's username is `admin`.

### CR-26 · Forgot Password with a 6-digit e-mail code (new, UC002 AF) (19 Nov 2026)
- **Student requirement:** users who forget their password must be able to reset it themselves.
- **Flow (2 steps):** (1) the user types e-mail, phone or username → the server e-mails a **6-digit code**; (2) the user types the code and a new password (same password rules as registration) → back to Login with "Your password has been changed".
- **Security decisions:**
  - Only an HMAC-SHA256 hash of the code is stored (new table `password_reset`); the code is valid for **15 minutes**, can be used **once**, and is refused after **5 wrong guesses**. A new code cancels the older one.
  - The answer to step 1 is the same whether or not the account exists (no account discovery). At most 5 codes per account per hour, plus the same 10-per-15-minutes IP limit as login.
  - Deactivated accounts get no code.
- **E-mail sending:** through `nodemailer` when SMTP settings are in `backend/.env`. During development (no e-mail account yet) the e-mail is printed in the backend terminal instead, so the code can be read there. Changing to real e-mail needs no code change.

### CR-27 · All registration fields are required except the emergency contact name (UC001, UC014) (19 Nov 2026)
- **Student decision:** a complete profile is needed for matching caregivers and for emergencies.
- Required for every role: name, username, e-mail, phone number, **home address**, password.
- Elderly: **medical notes** (the hint says to write "None" if there are none) and **emergency contact phone** are required; the **emergency contact name stays optional** (the phone is what matters in an emergency).
- Caregiver: **years of experience** and **specialization** are required.
- The same fields cannot be emptied later in Edit Profile or by the admin (server answers 400 "… is required"). The admin's own profile has no address.

### CR-28 · Sprint 2 implementation decisions (UC005-UC007, UC009, UC012, UC013, UC021, UC022) (20 Nov 2026)
- **One flow for service and companionship** (`POST /api/requests`, `requestType = service | companionship`).
  Service types (UC005): home cleaning, medical help, grocery help, transportation. Companionship (UC006): walk together,
  tea and a chat, read together, play games, or a typed activity. Every choice is a picture tile with read-aloud (CR-22/23).
- **Time rules:** at least 15 minutes from now (a caregiver must be able to get there), at most 60 days ahead;
  duration 15 min to 12 h (the app offers 30 min, 1, 2, 3, 4 h). Times are sent in UTC (CR-13).
- **Place:** the request uses the phone's GPS position (Android LocationManager, no Google Play services needed) plus the
  typed address for the caregiver. Without a position the request cannot be sent, because the recommendation is distance based (CR-05).
- **Recommendation (UC007) runs when the request is saved**; the Top-5 is returned in the same response and stored (CR-04).
  Extra hard filter: a caregiver already **assigned / in progress at an overlapping time** is left out.
  If nobody qualifies, the request stays `pending` and the elderly user can **Search again** later or cancel (UC007 AF1).
- **The elderly user chooses** one of the Top-5 (UC005 step 6) → status `recommended`, offered to that caregiver only.
  Decline or 30 minutes without an answer → **automatically offered to the next caregiver still waiting in the list**, in rank
  order, skipping anyone who became unavailable or busy (CR-02). The 30-minute check runs every minute on the server.
- **Phone numbers** of the elderly user and the caregiver are shown to each other only after the caregiver has accepted (privacy).
- **Notifications** (in-app; push comes in Sprint 3): new offer → caregiver; accepted, forwarded, nobody available, started,
  completed → elderly user; accepted, started, completed → linked family members (UC009 step 7); cancelled → the caregiver
  involved; new rating → caregiver.
- **Rating (UC022):** once per completed request, 1-5 stars (pictures) and an optional comment; the caregiver's average
  (`rating_avg`, `rating_count`) is recalculated from all ratings and immediately used by the recommendation.
- **Caregiver availability:** a switch on the caregiver dashboard; turning it on also sends the phone's position.
  Only approved caregivers can use Sprint 2 features (`requireApprovedCaregiver`).
- **Demo data for testing:** `npm run seed:demo` adds 6 approved caregivers 0.7-8.6 km around Sulaymaniyah city centre
  with different ratings and experience, so the ranking can be demonstrated (development only).

### CR-29 · Voice guidance and voice typing on the request form (UC005, UC006) (20 Nov 2026)
- **Student requirement:** elderly users who cannot read or type should still be able to request help. Typing and
  tapping keep working exactly as before; voice is an extra way, not a replacement.
- **Options considered:** (a) one free sentence ("I need someone to clean tomorrow morning") understood by the app — rejected:
  needs natural-language understanding, mistakes cannot be checked by someone who cannot read (e.g. a wrong time), and speech
  recognition for Kurdish is weak; (b) **voice guidance + microphone on the text fields — chosen**; (c) answering every question
  by voice — more errors for little gain, because every choice already has a picture.
- **What was built:**
  - Every question of the form has a **speaker button** that reads the question and its choices; the **first question is read
    automatically** when the form opens. Picture choices still read their name on long press (CR-23).
  - A **microphone button** on the address, notes and "something else" fields opens the phone's own speech recogniser
    (English, as the app); the spoken sentence becomes the text. No microphone permission is needed by ELDERA itself.
  - Before sending, the app shows and **reads back the whole request in one sentence** with its picture
    ("Home cleaning, tomorrow, Saturday 21 November, at 9:00 AM, for 1 hour, at 12 Rose Street. Is this right?") → **Yes, send** / **Change**.
  - Each recommended caregiver card has a **Listen** button ("Best match. Shilan Rauf. 0.7 kilometres away. Rating 4.9 out of 5
    stars. 12 years of experience."), and the status card of a request can be read aloud.
- Caregiver dashboard tiles no longer have read-aloud buttons (caregivers can read; found in the student's test).
- Request form: when *Today* is chosen, times that have already passed are disabled and an "In 1 hour" choice is offered
  (found in the student's test: a past time gave a confusing message).
- Fixes after the student's test of CR-29:
  - Reading aloud **stops when the user leaves the page** (or the app goes to the background); before, the question kept being
    read on the next page.
  - Tapping the microphone first stops the app's own voice, so the recogniser hears the user and not the app.
  - If nothing was recognised, the app says "Sorry, I did not hear anything. Check the microphone and try again."
  - On the emulator the PC microphone must be switched on (Extended controls → Microphone → *Virtual microphone uses host
    audio input*, or `adb emu avd hostmicon`); it is off by default, so the recogniser heard nothing.

### CR-30 · Sprint 3 implementation decisions (UC003, UC004, UC011, UC017, UC023) (20 Nov 2026)
- **No database change:** the PSM 2 schema already had `sos_alert`, `medication`, `medication_schedule`, `medication_log`,
  `chat_message`, `notification` and `device_token` (CR-05 to CR-11).
- **Notifications (UC017, CR-11):** one notifier stores every notification (in-app list), sends it at once over
  **Socket.IO** to the user's connected phones, and over **FCM** when `FCM_SERVICE_ACCOUNT` is set. FCM is **optional**:
  without a Firebase project everything works while the app runs; FCM adds delivery to a closed app
  (`docs/FIREBASE_SETUP.md`). Pushes are data-only so the app builds the notification itself (same look, SOS uses a loud
  alarm channel). The bell shows the unread count; opening the list marks all as read; tapping a notification opens the
  right screen (SOS, chat, medicine, request). Android 13+ asks for the notification permission after login.
  **FCM switched on** (20 Nov 2026, Firebase project "ELDERA", Analytics and Gemini off): checked on the emulator, a
  notification reached the app while its process was not running. Firebase keys stay out of Git
  (`android/app/google-services.json`, `backend/firebase-service-account.json`).
- **SOS (UC003, CR-06):**
  - **Recipients:** confirmation dialog → GPS position (the home location if GPS is off or not allowed).
    Recipients are the current caregivers, available caregivers within 10 km (same Haversine as CR-04) and approved family.
  - **Feedback to the elderly user:** they see **who was told and why**, and the result is read aloud. Pressing SOS
    again while an alert is active shows the same alert (nobody is told twice).
  - **Nobody reachable:** red "Please call now" with a big button that dials the emergency contact.
  - **Helpers:** they get a red banner on the dashboard and see the address, phone, medical notes and emergency contact,
    with **Call**, **Open the map** and **Mark as handled**. Handling or cancelling (AF2, "I am safe") tells everybody else.
- **Medicines (UC023, UC004, CR-07):**
  - **Medicine list:** the elderly user, an approved family member or a caregiver with an active request manages
    medicines. Each medicine has 1–6 daily times, chosen with four picture buttons (sunrise 8:00, sun 13:00,
    sunset 18:00, moon 21:00) or "Other time"; voice typing on every field.
  - **Reminders:** local exact alarms that also ring offline, after a reboot and over the lock screen. The reminder is a
    full screen with the picture, the medicine read aloud, and **I took it** / **Remind me in 15 minutes**. No answer →
    second reminder after 15 minutes. No answer again → **missed**. Each dose result is saved on the phone, sent when
    online (safe to send twice; "taken" wins over "missed"), and a new missed dose notifies the family **once**.
  - **Display:** a "Today" list shows Taken / Missed / Now / Later / Earlier. Family and caregivers also see the
    last 7 days. Changing a medicine keeps the history of times that stay; removing is a soft delete.
  - **Testing:** `REMINDER_REPEAT_MINUTES=1` in `android/local.properties` shortens the 15 minutes for manual tests only.
- **Chat (UC011, CR-09):**
  - **Delivery:** real time over Socket.IO (`chat:send` with acknowledgement); if the live connection is down, the
    message is sent over REST.
  - **Contacts:** the CR-09 rules decide who appears. A caregiver stays a contact after the request is completed
    ("has or had"); caregivers waiting for approval and admins have no chat.
  - **Features:** unread counts, "Seen", 1–1000 characters. A message notification is not shown while that
    conversation is open.
  - **For elderly users:** voice typing, a speaker on every received message, and quick replies ("I am fine",
    "Please call me", "Thank you", "Yes", "No").
- **Request details (Sprint 2 screens):** "Message <name>" for the elderly user and the caregiver who accepted; "Medicines
  of <name>" for the caregiver while the request is assigned or in progress.
- **Found while taking the Sprint 3 screenshots (20 Nov 2026):** (1) a dose time sent with milliseconds gave a 500 error
  (MySQL rounds DATETIME to seconds, so the saved dose was not found again) → the server now drops milliseconds; new test.
  (2) In a family member's chat the elderly user was labelled with the family member's own relationship ("Your Daughter")
  → now "Your relative" (the relationship words come with family linking in Sprint 4).
- **Family member screens** for SOS alerts, medicines and chat work as soon as a family link is approved; linking itself
  (UC018 / UC024) is Sprint 4. The backend rules for family are already built and tested.

### CR-31 · Sprint 4 implementation decisions (UC008, UC018, UC020, UC024) (20 Nov 2026)
- **Family linking (UC018, UC024, CR-08):**
  - **How to find the relative:** the family member uses the elderly user's **email, phone number or username**
    (CR-25; PSM 1 said ID or email) and chooses how they are related (Son, Daughter, … or "Other").
  - **Not found (EF1):** the same 404 for an unknown account, another role or a deactivated account, so roles cannot be guessed.
  - **Already linked or waiting (AF1):** 409.
  - **Answer:** the elderly user gets a notification and a **My Family** screen (new dashboard tile) with large
    **Yes, accept / No, decline** buttons; the request is read aloud. A declined request can be sent again.
  - **Removing:** either side can remove a link. Every step notifies the other person.
  - **What a link gives:** the phone numbers are shared only after acceptance. An approved link gives SOS alerts,
    missed-medicine alerts, chat, the medicine list and the dashboard (Sprint 3 rules).
- **Family dashboard (UC008):**
  - **Opening it:** the family home shows one card per linked relative; the "Monitoring" tile opens it directly when
    there is only one relative.
  - **Content:** call and message buttons, a red banner while an SOS is active, "Medicines today" (taken of
    planned, missed), "Next care visit", and the **updates of the last 14 days** (requests, SOS alerts, medicine doses)
    newest first.
  - **Details:** tapping an update opens its details: the request (read only), the SOS alert or the medicines.
    With nothing to show it says "No updates available" (EF1).
- **Admin request monitoring (UC020):** a third **Requests** tab in the Administrator Panel. Admins filter by status
  (chips show how many requests each status has; tapping the chosen one again shows all, AF1) and by type, and search by
  elderly user, caregiver or request number. The request details are read only.
- The family home card "No elderly relative linked yet" (Sprint 1) now shows the real links.

### CR-32 · Release APK 1.0.0 (20 Nov 2026)
- Signed release APK (`dist/ELDERA-1.0.0.apk`, versionCode 10) with a project release key. The key and its
  password stay out of Git (`android/keystore/`, `android/keystore.properties`). Every later APK uses the same key and a
  higher versionCode, so it installs over the previous one (`docs/RELEASE.md`).
- Release builds stay HTTPS-only, with one exception: cleartext HTTP to `127.0.0.1` / `localhost`. This is the backend
  on the student's PC, reached through `adb reverse` during the demo. A cloud deployment would use HTTPS only.

### CR-33 · Fresh green theme and new login layout (21 Nov 2026)
- **Student's request:** use the green-and-white look of a reference design the student chose, with exactly its greens.
  This replaces "Sage & Honey" (CR-21).
- **Colours (taken from the picture):** headers go from deep olive **#304711** to lime **#8ABF3B**, white text on
  the header. The background is white; cards and text fields are very light green-grey **#F1F3EE**.
- **Buttons and top bars:** main buttons and top bars use the same dark-to-bright gradient. The coloured buttons
  (SOS red, success green) stay solid so their meaning does not change. Status-bar icons are white.
- **Login:** green header with ELDERA, a short line and the picture; "Welcome back" moved above the first field;
  very faint light-green circles in the background; "Forgot your password?" on the right, above **Log In**.
- Text contrast was kept: white is only used on the darker part of the gradient, and dark text sits on white or light cards.
- The dashboard header stays fixed; only the content below it scrolls.
- Every Material colour role is set, so no default Material purple appears: dialogs and menus are white, and selected
  chips, tabs and pickers are light green. The Android system dialogs (e.g. the location permission) follow the
  phone's own theme and cannot be styled by the app.

### CR-34 · No automatic reading aloud (21 Nov 2026)
- **Student's request:** screens no longer start talking when they open. The user taps a speaker button when they need
  something read. This changes CR-29, where the first question was read automatically.
- **Removed:** the first question of the request form; the "Is this right?" summary; the SOS question and result;
  the family link request on My Family; and the medicine form (saved message and picked times).
- **Kept:** every speaker button, and the long press on picture tiles.
- **Still automatic:** the medicine reminder that rings over the lock screen. It is an alarm rather than a screen the
  user opens, so it reads the medicine once when it rings.

### CR-35 · Dashboard design A and daily mood check-in (21 Nov 2026)
- **Student's choice:** design **A, "Clean list"**, picked from several dashboard mock-ups. It replaces the
  two-column picture tiles (CR-22) on the elderly, caregiver and family dashboards.
  - Each action is a white row with a thin border: a line icon in a light-green square, the title, and one short line
    of live information. Examples: "Next: Amlodipine, 8:00 PM" for the next medicine today, or "1 new message" for
    unread chats, with a red number on the icon.
  - Each row has a green speaker button (CR-34). The long press of the old tiles is gone.
  - The line icons are from Tabler Icons (MIT, see `docs/branding/THIRD_PARTY_NOTICES.md`).
  - The 3D pictures are still used inside the screens (request form, medicine times, SOS).
- **Background circles:** the very faint circles of the login screen are also drawn behind the dashboard content.
- **"How do you feel today?" (new, student's request):**
  - A green card under the SOS card on the elderly dashboard with three faces: Good, Okay and Not well. The chosen
    face turns white, and the answer can be changed the same day.
  - The backend stores one answer per day (new table `mood_checkin`, `/api/moods`, migration
    `002_mood_checkin.sql`). The day is the phone's own date.
  - Linked family members get a notification when the answer is new or changed. "Not well" is sent as a
    `mood_alert` with "You may want to call."
  - The family dashboard shows today's answer; "Not well" is shown in red.
- **Tests:** 3 backend API tests (220 in total) and 2 Android tests (the next-medicine line, and saving the mood with
  rollback on failure).

### CR-36 · Press-and-hold SOS, one loading picture, circles on every screen (21 Nov 2026)
- **SOS (student's design; this replaces CR-06's "Are you sure?" question):**
  - Tapping the SOS card no longer asks a question. It opens a red "Emergency SOS" screen with a big white SOS button.
    The alert is sent only after the button is **held for 3 seconds**: a white ring fills while it is held, and letting
    go earlier sends nothing. This still stops alerts sent by accident, which was the reason for CR-06.
  - The screen shows:
    - the phone's place with a green **Live** badge (street and town from the phone; the home address when there is
      no GPS);
    - **who will be told**, from a new endpoint `GET /api/sos/preview`. It uses the same rules as sending, and
      nothing is sent or saved.
  - After sending, an **Alert Status** page shows a green tick, "SOS Alert Sent!", the location, time and status,
    every notified contact with a tick, "Call my emergency contact", and an outlined **Cancel Alert** button.
  - TalkBack users can also send the alert with the button's "Send emergency alert" action.
- **Loading:** every page now waits with the same picture (the grandmother by the window), a short sentence and a
  progress bar.
- **Background:** the faint green circles are drawn behind every screen, through a shared `ElderaScaffold`.
- **Request form:** the service types and companionship activities are square white tiles with green line icons
  (Tabler). A chosen tile turns light green with a thick rim and a tick. The section speaker buttons use the same
  green line icon.
- **Tests:** 1 backend test for the preview (221 in total) and 1 Android test for the hold screen.

### CR-37 · Caregiver and family pages match the elderly design; no speakers for them (21 Nov 2026)
- **Student's request:** fix everything on the caregiver and family pages so they look like the elderly user's pages,
  and remove the read-aloud speakers for these two roles.
- **No speakers for caregivers and family members:** they read for themselves.
  - The family dashboard rows show a `>` arrow instead of a speaker, like the caregiver dashboard.
  - The request details page shows the speaker only to the elderly user who made the request.
  - Speakers stay everywhere on the elderly user's pages (CR-23, CR-34).
- **Same look as the elderly pages (design A):**
  - Cards are white with a thin border. Objects are shown as green line icons in light-green squares, not 3D pictures.
  - Pictures of people stay, as on the elderly SOS pages.
- **Changes per page:**
  - Caregiver dashboard summary (rating, experience, availability), with star, briefcase and person-with-tick icons.
  - The "waiting for approval" page.
  - Availability.
  - New Requests and My Schedule list rows (with a `>` arrow), and the request details page.
  - Family relative card (with a `>` arrow).
  - Zahra's page:
    - "Medicines today" and "Next care visit" cards;
    - the "Last 14 days" list (SOS, medicine and request icons tinted by status);
    - the red active-SOS card, which uses the same SOS picture as the elderly SOS card.
  - The helper's emergency alert page and dashboard alert banner.
  - The administrator's request rows.
- The elderly user's "My Requests" list is built from the same code, so it gets the same rows. The rows match the line
  icons of the request form.
- New Tabler line icons: star, briefcase, hourglass, alert-triangle.

### CR-38 · Family members can rate the caregiver (21 Nov 2026)
- **Before:** in UC022 only the elderly user could rate the caregiver after a completed service.
- **Now:** an **approved family member** may also rate it, from the same request page ("Rate the caregiver", 1–5
  stars and an optional comment). Some elderly users cannot rate themselves.
- **Rules:**
  - A request still has **one** rating, from whoever rates first. A second try gets "This service has already been
    rated".
  - A family member whose link is not accepted yet cannot rate (404). Caregivers cannot rate (403). The administrator
    only looks.
  - The caregiver's notification says who rated, e.g. "Sara Ahmed (Zahra Ahmed's family) rated your service 5 out of 5."
- When the caregiver completes a service, the family notification now also says "You can now rate the service."
- **Tests:** 1 backend test (222 in total).

### CR-39 · Wellbeing insight (AI) and "no news" alert (22 Nov 2026)
- **Why:** the project is "Smart Elderly Care using AI". Before this change, the only smart part was the caregiver
  recommendation. The app already collects signals every day but only showed them.
  - It now looks at them together, finds worrying patterns and tells the family.
  - Most care apps only display data, so this sets ELDERA apart.
- **Risk model (explainable):** a score from 0 to 100, with fixed weights like the recommendation algorithm.
  - Every point can be traced to one factor:

    | Factor | Weight | Value (0–1) |
    |---|---|---|
    | Mood | 30 | ("Not well" days + 0.3 × "Okay" days) in the last 3 days ÷ 3 |
    | Medicines | 25 | missed doses ÷ due doses in the last 3 days |
    | SOS | 15 | alerts in the last 7 days that were not cancelled ÷ 2 (a false alarm does not count) |
    | App use | 15 | < 24 h since last use = 0, 24–48 h = 0.5, more = 1 |
    | Health | 15 | blood pressure / sugar readings out of range ÷ readings, last 3 days (CR-41) |

  - Levels: **low** below 30, **medium** 30–59, **high** 60 and above.
  - Each non-zero factor gives a sentence for the family, for example 'Said "Not well" on 3 of the last 3 days' or
    "Missed 2 of 6 medicine doses in the last 3 days".
- **Alerts to the family:**
  - At medium or high, approved family members get a notification (`wellbeing`): "Keep an eye on Zahra Ahmed"
    (medium) or "Zahra Ahmed may need help" (high), with the reasons.
  - Once a day. The same day again only if the level rises from medium to high.
- **"No news" alert:**
  - Rule: after 12:00 (`NO_NEWS_HOUR`), the elderly user has neither opened the app nor answered "How do you feel
    today?" since midnight.
  - The family is told once that day: "No news from Zahra Ahmed today … You may want to call."
  - For someone who lives alone this matters as much as SOS: a person who has fallen may not be able to press SOS.
- **How it runs:**
  - A background job checks every elderly user with family every 15 minutes (`WELLBEING_CHECK_MINUTES`).
  - A new mood answer is checked at once.
  - The last use of the app is stored as `users.last_active_at`, updated at most every 5 minutes.
  - Accounts with no record yet count as unknown, not as inactive.
  - Alerts already sent are kept in the new table `wellbeing_alert`.
  - Migration: `003_wellbeing.sql`.
- **Family page:** a "Wellbeing" card shows the level, the score and the reasons. A bar per factor shows "what the
  score is made of". Tapping a wellbeing, "no news" or mood notification opens the relative's page.
- **Tests:** 12 backend tests:
  - the model, with BVA on the level limits 29/30 and 59/60 and on 24 h of inactivity;
  - the data, the alerts once a day and rising, the false alarm, the last-activity record;
  - the "no news" limit at 12:00, and the background job.

### CR-40 · Offline SOS by text message (22 Nov 2026)
- **Problem:** SOS needs the internet. With no internet (no data, a weak signal, or the server down) the alert never
  arrived, which is exactly when help is needed most.
- **Now:** when the alert cannot reach the server, the phone sends a normal **SMS to the elderly user's emergency
  contact**. SMS works without mobile data.
  - The text has the name, the place and a map link, e.g. "EMERGENCY (ELDERA): Zahra Ahmed needs help now. Place:
    Sulaymaniyah. Map: https://maps.google.com/?q=35.56170,45.43290 Please call or go there. (Sent by SMS: no
    internet.)"
  - The text is short enough for at most two SMS.
- **Permission:** the app asks for SMS permission when the SOS screen opens, after location, and only if there is an
  emergency contact. Without the permission, the messages app opens with the text ready and the user presses Send.
- **Only for "no internet":** if the server answers with an error, the hold screen comes back as before, because the
  server is working and the user can try again. Nothing is sent twice.
- **Result page:**
  - "Text message sent" with the contact's number;
  - a red "Call my emergency contact" button;
  - "Try again with internet", which sends the normal alert to everybody once the connection is back.
- **Tests:** 2 Android tests:
  - the fallback happens only on a network error, and retrying works afterwards;
  - the text, with and without a place.
- **On the emulator:** with the server connection cut, holding SOS put the SMS in the phone's Sent box.
### CR-41 · Blood pressure and blood sugar readings (22 Nov 2026)
- **New feature:** the elderly user, an approved family member or the caregiver working for them now records **blood
  pressure** (top and bottom number, mmHg) and **blood sugar** (mg/dL, before eating / after a meal / other time).
  The access rules are the same as for medicines.
- **Ranges** (simple home-monitoring limits shown to the family, not a diagnosis):

  | Reading | Low | High |
  |---|---|---|
  | Blood pressure | below 90 / 60 | 140 / 90 or above |
  | Blood sugar | below 70 | above 130 before eating, above 180 after a meal, above 200 at another time |

- **Out-of-range reading:** approved family members are told ("Zahra Ahmed's blood sugar is high … 250 mg/dL (before
  eating)"), except the person who entered it. The reading counts in the wellbeing score: the **Health** factor of
  CR-39 is out-of-range readings ÷ readings in the last 3 days.
- **"Latest"** means the last one *measured*, so a reading entered later for an earlier time does not replace it.
- **API:** `GET/POST /api/vitals/readings`, `DELETE /api/vitals/readings/:id`. `/api/health` stays the server check.
  New table `health_reading`, migration `004_health_reading.sql`.
- **App:**
  - "My Health" page: latest of each kind with Low/Normal/High, "Add" forms with large number fields, a 30-day line
    chart with the limits dashed and out-of-range points in red, and the list of readings. It has a speaker for the
    elderly user.
  - Elderly dashboard row: "My Health — BP 128/82 · Sugar 165".
  - "Health readings" card on the family member's view of the relative.
  - "Health of Zahra" button for the caregiver on the request page.
  - A health notification opens the relative's page.
- **Tests:**
  - 27 backend tests: EP/BVA on every range limit, saving and listing, family alert, wellbeing factor, access for each
    role, 7 invalid inputs, "latest" by time, and removing a reading.
  - 1 Android test: the form limits.
### CR-42 · APK 1.0.1 for a phone on Wi-Fi, no cable (22 Nov 2026)
- **Student's request:** an APK that can be sent by Telegram and installed on a phone, with no cable to the laptop,
  not even the first time.
- **Server address on the phone:** the login screen shows "Server: http://…:3000". Tapping it lets the user:
  - type the computer's Wi-Fi address (e.g. `192.168.1.20`; port 3000 and `/api` are added);
  - **Test connection** (calls `/api/health`);
  - **Save**, which restarts the app with the new address.

  So the same APK works on any Wi-Fi. The address is kept on the phone (`ServerConfig`).
- **Built-in address:** `./gradlew assembleRelease -PapiBaseUrl=http://<computer>:3000/api/`. APK 1.0.1 was built with
  `172.20.10.3`, the laptop's address on 22 Nov.
- **Release network rule:** plain HTTP is allowed, because the demo server on the student's computer has a local
  address that changes and no HTTPS certificate. Android cannot allow "any local address" only. A cloud deployment
  would use HTTPS and turn this off again. This replaces CR-32's "127.0.0.1 only" rule.
- **Version:** versionCode 11 / 1.0.1. It is signed with the same key as 1.0.0, so it installs over it.
- **Checked on the emulator:** with the address set to `172.20.10.3` and no `adb reverse`, Test connection, Save
  (restart) and logging in all worked.
### CR-43 · Online server (Railway): APK 1.0.2 works on any phone, anywhere (22 Nov 2026)
- **Student's request:** send the APK by Telegram, install it, and it works, with no laptop or shared Wi-Fi.
- **Deployment:** the backend and a MySQL 8 database run on **Railway** (project `eldera`, services `api` and `MySQL`)
  at **https://api-production-9d0c289e.up.railway.app**, with HTTPS from Railway.
  - The database has no public address. Only the API reaches it, over Railway's private network.
  - Settings are Railway variables:
    - `DB_*` point to the MySQL service;
    - a new random `JWT_SECRET`;
    - `NODE_ENV=production`;
    - `FCM_SERVICE_ACCOUNT` empty, so phone push is off (see below).
- **First start:** `npm start` now runs `scripts/init-db.js` first.
  - On an empty database it builds every table and loads `backend/cloud/eldera-dump.sql`, a copy of the development
    database with the demo accounts and data. The copy is not in Git.
  - When the tables exist it does nothing, so local starts are unchanged.
- **Deploy again after a change:** in `backend`, run `railway up --service api`.
- **APK 1.0.2** (versionCode 12) is built with the online address. It can still be changed on the phone (CR-42).
- **Checked:**
  - `/api/health` answers "ok";
  - the family member's login and overview work over the internet;
  - on the emulator, a clean install of 1.0.2 with no `adb reverse` logged in and opened the dashboard.
- **Limits:**
  - Push notifications with the app closed (FCM) are off on the online server, because the Firebase key is not
    uploaded. Notifications still arrive while the app is open (Socket.IO).
  - Railway's free trial credit is limited. If it runs out, the server stops until a plan is chosen.
### CR-44 · Always left to right (APK 1.0.3) (22 Nov 2026)
- **Found on the student's phone:** the phone's language is Persian, which is written right to left. So Android
  mirrored every screen of the English app: texts moved to the right and punctuation jumped to the other end, e.g.
  "?ELDERA" and ".right at your home".
- **Fix:** the app is laid out left to right everywhere (`ElderaTheme` provides `LayoutDirection.Ltr`;
  `android:supportsRtl="false"`), whatever language the phone uses.
- **Checked:** on the emulator with the app language set to Persian (`fa-IR`), the login screen looks the same as in
  English.
- APK **1.0.3** (versionCode 13), on the online server.
### CR-45 · Server address hidden (APK 1.0.4) (22 Nov 2026)
- **Student's request:** remove the "Server: …" line under the login form. Since CR-43 everyone uses the online
  server, so ordinary users never need it.
- The line is gone. The dialog to change and test the address (CR-42) is still there, but it is hidden: a
  **long press on the word "ELDERA"** at the top of the login screen opens it, e.g. if the server ever moves.
- APK **1.0.4** (versionCode 14). Checked on the emulator: no Server line; the long press opens the dialog.
### CR-46 · Online server complete: push, Iraq time, e-mail (22 Nov 2026)
- **Push with the app closed (FCM)** now works on the online server.
  - The Firebase key is stored as a Railway variable (`FCM_SERVICE_ACCOUNT_JSON`, base64), never in Git. `push.js`
    reads it from there; locally it still reads the file.
  - Checked: Zahra's "Not well" reached Sara's emulator as a phone notification while the app was in the background.
- **Time zone:** the server runs on Iraq time (`TZ=Asia/Baghdad`). "Today", the mood day and the 12:00 "no news" limit
  are now the users' local time. Before, the server used UTC, 3 hours behind.
- **Forgot-password e-mail:** Railway's trial plan blocks SMTP, so `mailer.js` can send through **Brevo**'s HTTPS API
  when `BREVO_API_KEY` is set. The sender is `MAIL_FROM`, a sender address verified in Brevo.
  - Without the key the code is only written to the server log, as before.
  - The student creates the free Brevo account and puts the key on Railway; the key is never in Git or in chat.
- 261 backend tests passing.

---

## C. Database changes (implemented in `database/init/01_schema.sql`, Sprint 1)

PSM 1 had 7 tables; PSM 2 has **13**. Naming changed to `snake_case` (MySQL convention).

| Table | Change |
|---|---|
| `User` → `users` | + `latitude`, `longitude`, `is_active`, `approval_status` (replaces `isApproved`), `rating_avg`, `rating_count`, `emergency_contact_phone`, `updated_at`; `password` → `password_hash`; `experience` → `experience_years`; `availability` → `is_available`; `permissions` → `admin_permissions`; − `linkedElderlyID`, `relationship` (moved to `family_link`), `location` (now lat/lng + `address`), `rating` (now computed average). CHECK constraint: only caregivers have `approval_status`. |
| `service_request` | + `request_type ENUM(service, companionship)`, `service_category`, `activity`, `scheduled_at`, `duration_minutes`, `address`, `latitude`, `longitude`, `created_at` (was `requestDate`), `updated_at`, `started_at`, `completed_at`, `cancelled_at`; status enum per CR-01 |
| `caregiver_recommendation` | `rank` → `rank_position` (`RANK` is a reserved word in MySQL 8); + `distance_km`, `offer_status ENUM(waiting, offered, accepted, declined, expired)`, `offered_at`, `responded_at`; score 0–100, rank 1–5 enforced |
| `sos_alert` | `location` → `latitude`, `longitude`, `address`; + `resolved_at`, `resolved_by`, `cancelled_at`; status `active/resolved/cancelled` |
| `MedicationReminder` → `medication` + `medication_schedule` + `medication_log` | medicine (with `created_by`), its daily `time_of_day` values, and a taken/missed log with `reminder_count`, `snooze_count`, `acknowledged_at` (one row per dose, unique) |
| `family_link` (new) | `family_id`, `elderly_id`, `relationship`, `status ENUM(pending, approved, rejected)`, `requested_at`, `responded_at` |
| `caregiver_rating` (new) | `request_id` (unique — one rating per request), `elderly_id`, `caregiver_id`, `stars 1–5`, `comment` |
| `device_token` (new) | FCM tokens, several per user |
| `notification` | + `title`, `related_id` |
| `chat_message` | unchanged apart from naming; CHECK sender ≠ receiver |
| `users` (CR-25) | + `username` (unique); `phone_number` now unique |
| `password_reset` (new, CR-26) | `user_id`, `code_hash` (HMAC-SHA256), `expires_at`, `attempts`, `used_at`, `created_at`; deleted together with the user |

Additional database decisions:
- **CR-12 · Data integrity in the database, not only in code:** CHECK constraints (MySQL 8.0.16+) for lat/lng ranges, rating 1–5, score 0–100, rank 1–5, request duration 15–720 min, "taken" log needs an acknowledgement time, service requests need a category.
- **CR-13 · Times stored in UTC** (`DATETIME`, server time zone +00:00); medication `time_of_day` is the elderly user's local time because reminders fire on the phone.
- **CR-14 · Emergency contact phone** added next to the emergency contact name so the SOS screen can offer a "call" button.
- **CR-15 · Admin seed:** one admin (`admin@eldera.test`) inserted by `02_seed_admin.sql` with a bcrypt (cost 12) hash; there is no API to create admins.

---

## D. Technology / environment changes

| Item | PSM 1 | PSM 2 | Why |
|---|---|---|---|
| Node.js | ≥ 14 | **24 LTS** (installed) | 14 is end-of-life |
| JDK | ≥ 11 | **21** (Android Studio bundles its own JBR) | current Android Gradle Plugin needs ≥ 17 |
| Android UI | not specified | **Jetpack Compose + MVVM + Repository** (CR-18) | modern recommended stack; clean layer split for Chapter 5 |
| Android SDK | API ≥ 26 | minSdk **26**, compile/target **37** (Android 17) | keeps Android 8.0+ requirement |
| Android build | — | AGP 9.1, Gradle 9.3.1, Kotlin 2.4, Compose BOM 2026.08, Retrofit 3, kotlinx.serialization, DataStore | current stable versions |
| Android testing | — | JUnit 4 + kotlinx-coroutines-test + OkHttp MockWebServer (29 unit/integration tests) | ViewModels and data layer tested without a device |
| MySQL | 8.0, installed locally | **MySQL 8.4 LTS in Docker (`docker-compose.yml`)** | one-command reproducible setup; 8.4 is the current long-term-support release |
| Real-time chat | not specified | **Socket.IO** | real-time requirement of UC011 |
| Express | "latest" | **Express 5** | native async error handling |
| Backend testing | Postman only | **Jest + Supertest** automated tests, **plus** a Postman collection for manual testing | repeatable regression tests; evidence for the STD |
| HTTPS | everywhere | HTTP on the local dev network (debug build only); HTTPS when deployed to cloud | no certificate on a local laptop server |
| Test device | physical Android device | **Android Emulator (API 37)**; physical device when available | no dedicated phone |
| Language | — | English only | |
| Schedule | 4 sprints × ~3 weeks | 4 sprints in **1 Oct – 10 Dec 2026** (see `docs/planning`) | actual PSM 2 deadline |

---

## E. PSM 1 documentation errors to fix when updating the reports

1. STD TC011–TC019 bodies are copies of the SOS test — rewrite for their real use cases.
2. STD use-case numbers are shifted by one vs. SRS (STD UC002 = SOS, SRS UC003 = SOS); TC009 "Manage Users" actually tests caregiver approval.
3. Chapter 4 summary says "ten sequence / eleven activity diagrams" — report has 19 SD and 20 AD. SDD labels AD007 twice.
4. "Tables 4.11–4.17" in §4.4.2 should be "Tables 4.21–4.27".
5. Sprint naming: Ch 4/5 say survey = Sprint 1, design = Sprint 2, Objective 3/4 = Sprint 3/4; Ch 3 says PSM 1 = Sprint 0 and PSM 2 = Sprints 1–4.
6. Survey: "30 participants" but most percentages use 29 as denominator; "22 respondents" to the satisfaction question vs 41.4 % prior users; Objective 1 mentions interviews that were not done.
7. Three project names used (ELDERA / Smart Elder Care Mobile Application / Smart Elderly Care System using AI) — pick one.
8. Matric number QIU231SECJ005 vs QIU230005 (Appendix E).
9. Appendix E lists a "Waterfall Methodology Justification" prompt although Scrum was chosen.
10. STD template requires **Actual Result + Pass/Fail** and **Test Approach Analysis (EP/BVA)** — missing in PSM 1 STD.
11. Add a separate **Problem Statement** section to Chapter 1 (sample PSM 2 thesis has one).
