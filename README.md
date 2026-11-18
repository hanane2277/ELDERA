# ELDERA — Smart Elderly Care System using AI

Final Year Project (PSM 2), Bachelor of Computer Science (Software Engineering).

Native Android app (Kotlin, Jetpack Compose) + Node.js/Express REST & Socket.IO backend + MySQL 8,
with a rule-based AI caregiver recommendation engine and Firebase Cloud Messaging notifications.

## Repository layout

| Folder | Contents |
|---|---|
| `android/` | Android app (Kotlin, Compose, MVVM + Repository) |
| `backend/` | Node.js + Express API, Socket.IO chat, recommendation engine, MySQL schema & seed |
| `docs/` | Planning (Gantt), screenshots checklist, test data, thesis material |
| `CHANGES.md` | All design refinements made since PSM 1 |

## 1. Database (MySQL 8.4 in Docker)

Requirements: Docker Desktop running ("Engine running").

```bash
cp .env.example .env          # first time only (development passwords)
docker compose up -d          # starts container "eldera-mysql" on port 3306
bash database/tests/run_db_tests.sh   # 30 automated database tests
```

- Schema: `database/init/01_schema.sql` (12 tables) · Admin seed: `database/init/02_seed_admin.sql`
  (the development admin email/password are written in the comment at the top of that file).
- The `init` scripts run **only when the data volume is empty**. To rebuild the database from scratch:
  `docker compose down -v && docker compose up -d`
- Connect with MySQL Workbench / DBeaver: host `127.0.0.1`, port `3306`, user/password from `.env`.

## 2. Backend (Node.js + Express)

Requirements: Node.js 20+ (24 installed), database container running.

```bash
cd backend
npm install                   # first time only
cp .env.example .env          # first time only, then put a long random JWT_SECRET in it
npm test                      # 78 automated tests (uses a separate eldera_test database)
npm run dev                   # starts the API on http://localhost:3000 (auto-restart on save)
```

- Health check: open http://localhost:3000/api/health in a browser → `"database":"connected"`.
- Endpoints and validation rules: [`backend/API.md`](backend/API.md).
- Manual testing: import `backend/postman/ELDERA_Sprint1.postman_collection.json` into Postman and run the requests top to bottom.

Setup instructions for the Android app are added when it is built.
