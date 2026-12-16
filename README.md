<div align="center">

# ELDERA — Smart Elderly Care System using AI

**An Android app that connects elderly people living alone with their families and nearby caregivers,<br>
with an explainable AI caregiver recommendation, emergency SOS alerts, medicine reminders and real‑time chat.**

![Kotlin](https://img.shields.io/badge/Kotlin-Jetpack%20Compose-7F52FF?logo=kotlin&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-Express-339933?logo=nodedotjs&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.4-4479A1?logo=mysql&logoColor=white)
![Socket.IO](https://img.shields.io/badge/Socket.IO-real--time-010101?logo=socketdotio)
![Firebase](https://img.shields.io/badge/Firebase-Cloud%20Messaging-FFCA28?logo=firebase&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/tests-435%20passing-brightgreen)

[![Download APK](https://img.shields.io/badge/Download-APK%201.0.4-304711?style=for-the-badge&logo=android&logoColor=white)](https://github.com/hanane2277/ELDERA/releases/latest)

<img src="docs/readme/hero.png" alt="ELDERA screens: elderly home, recommended caregivers, SOS alert, medicine reminder, wellbeing score, chat" width="100%">

</div>

---

## The problem

Older adults increasingly live alone while their children study or work far away. They need help with medicines,
emergencies, daily tasks and company, but existing apps solve only one of these at a time (medicine trackers,
companionship services, caregiver marketplaces), so families end up juggling several apps and care information is
scattered. ELDERA brings these needs together in **one app for four kinds of user**, designed first for people who
are not comfortable with smartphones.

## Highlights

- **AI caregiver recommendation (explainable).** When an elderly user asks for help, ELDERA filters approved
  caregivers who are free at that time and within 10 km (Haversine distance), then ranks them on a 0–100 score from
  proximity, rating and experience. The user sees *why* each caregiver was suggested, and if the chosen caregiver
  declines, the request is forwarded to the next best match automatically.
- **Wellbeing risk score with reasons.** A rule-based model combines mood check-ins, missed medicines, SOS alerts,
  app activity and blood pressure / sugar readings into a score that the family can understand
  (*"Missed 4 of 6 medicine doses in the last 3 days"*), and alerts the family when the pattern is worrying or when
  there has been no news for too long.
- **Emergency SOS.** Press and hold for 3 seconds; family members and the caregiver are alerted instantly with the
  live location (push notification + in-app banner). Without internet the app falls back to **SMS**.
- **Medicine reminders.** Full-screen reminder at each dose time, *"I took it"* / *"Remind me in 15 minutes"*, and the
  family is told when a dose is missed.
- **Real-time chat** (Socket.IO) between the elderly user, family members and caregivers, with voice typing and
  read-aloud.
- **Accessibility first.** Large text and buttons, a picture on every option, a speaker button that reads each row
  aloud, voice guidance on forms, and colours checked against WCAG contrast.
- **Four roles with role-based access control:** elderly user, family member, caregiver and administrator
  (who approves caregivers and follows every service request).

## Screenshots

| Elderly user | Family member | Caregiver | Administrator |
|:---:|:---:|:---:|:---:|
| <img src="docs/screenshots/s2-app-request-form.png" width="200"> | <img src="docs/screenshots/s4-app-family-dashboard.png" width="200"> | <img src="docs/screenshots/s2-app-caregiver-offer-detail.png" width="200"> | <img src="docs/screenshots/s1-app-admin-pending.png" width="200"> |
| Request a service | Family dashboard | New request | Approve caregivers |
| <img src="docs/screenshots/cr41-app-my-health.png" width="200"> | <img src="docs/screenshots/s3-app-sos-alert.png" width="200"> | <img src="docs/screenshots/s2-app-in-progress.png" width="200"> | <img src="docs/screenshots/s4-app-admin-requests.png" width="200"> |
| Blood pressure & sugar | SOS alert with location | Service in progress | Follow all requests |

## Architecture

```
┌──────────────────────────┐   HTTPS / REST (JWT)   ┌───────────────────────────────┐        ┌──────────────┐
│  Android app             │ ─────────────────────► │  Node.js + Express API        │ ─────► │  MySQL 8.4   │
│  Kotlin, Jetpack Compose │                        │  • auth, RBAC, validation     │        │  16 tables   │
│  MVVM + Repository       │ ◄──── Socket.IO ─────► │  • recommendation engine      │        └──────────────┘
│  Material 3, Retrofit    │      (chat, live)      │  • wellbeing model            │
└──────────────────────────┘                        │  • SOS, reminders, chat       │ ─────► Firebase Cloud Messaging
             ▲                                      └───────────────────────────────┘ ─────► Brevo (e-mail)
             └──────────────────── push notifications ─────────────────────────────────────── (FCM)
```

- **Android:** Kotlin, Jetpack Compose, Material 3, MVVM with repositories and a simple dependency container, Retrofit/OkHttp,
  Socket.IO client, AlarmManager for exact medicine reminders, Text-to-Speech and speech recognition.
  Minimum Android 8.0 (API 26).
- **Back end:** Node.js, Express, layered into routes → services → repositories, Zod request validation,
  JWT authentication with role-based access control, bcrypt password hashing, login rate limiting,
  40+ REST endpoints ([`backend/API.md`](backend/API.md)).
- **Data:** MySQL 8.4 in Docker Compose, 16 tables with foreign keys and check constraints.
- **Deployment:** the API and database run on Railway; the APK talks to it over HTTPS.

## Testing and results

| What | Result |
|---|---|
| Back-end unit and API tests (Jest + Supertest, separate test database) | **261** passing |
| Android unit tests (JUnit) | **86** passing |
| Black-box tests (equivalence partitioning + boundary value analysis) | **88 / 88** pass |
| Non-functional tests | slowest request 72 ms · SOS delivered in ≤ 108 ms · 50 concurrent users, 1 000 requests, 0 errors · 100 % availability over 120 checks |
| User acceptance test with **21 real users** (elderly people, family members, caregivers) | **83.3 %** of tasks done without help · mean **SUS 82.1** ("excellent") |

## Project structure

| Folder | Contents |
|---|---|
| [`android/`](android) | Android app (Kotlin, Jetpack Compose, MVVM + Repository) |
| [`backend/`](backend) | Express API, Socket.IO, recommendation engine, wellbeing model, tests |
| [`database/`](database) | MySQL schema, administrator seed and database tests |
| [`docs/`](docs) | Requirements (SRS), design (SDD), test documents (STD), UAT results, screenshots |
| [`CHANGES.md`](CHANGES.md) | Every design change made during development, with its reason |

## Run it locally

Requirements: Docker Desktop, Node.js 20+, Android Studio with an emulator (API 26+).

**1. Database (MySQL 8.4 in Docker)**

```bash
cp .env.example .env                  # first time only (development passwords)
docker compose up -d                  # starts container "eldera-mysql" on port 3306
bash database/tests/run_db_tests.sh   # automated database tests
```

The `init` scripts run only when the data volume is empty; `docker compose down -v && docker compose up -d`
rebuilds the database from scratch.

**2. Back end (Node.js + Express)**

```bash
cd backend
npm install
cp .env.example .env    # then put a long random JWT_SECRET in it
npm test                # automated tests (uses a separate eldera_test database)
npm run dev             # API on http://localhost:3000  —  check http://localhost:3000/api/health
```

**3. Android app**

1. Android Studio → **Open** → the `android` folder → wait for Gradle sync.
2. Start an emulator and press **Run ▶**. The build runs `adb reverse tcp:3000 tcp:3000`, so the app reaches the
   back end at `http://127.0.0.1:3000/api/`.
   (With an installed APK: press and hold the word **ELDERA** on the login screen to set the server address.)

```bash
cd android
./gradlew installDebug        # build and install on the running emulator / phone
./gradlew testDebugUnitTest   # Android unit tests
```

**Accounts:** the administrator is seeded by `database/init/02_seed_admin.sql` (development only — change the
password in any real deployment). Other users register in the app with **Create an account**; caregivers are
approved by the administrator. Optional demo caregivers: `cd backend && node scripts/seed-demo-caregivers.js`.

Push notifications and e-mail need Firebase and Brevo keys in `backend/.env` (names in `backend/.env.example`);
without them the app still works with in-app notifications.

## About

Final Year Project, Bachelor of Computer Science (Software Engineering), Faculty of Computing,
Universiti Teknologi Malaysia, 2026. Developed with the Agile Scrum method over a planning sprint and four
development sprints.

**Author:** Hanane Mohsen Molla Mirzaie · [GitHub @hanane2277](https://github.com/hanane2277)
