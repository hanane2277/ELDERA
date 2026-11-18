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

## Sprint 2 — Care Services
- (filled in when Sprint 2 code is done; must include the recommendation engine scoring function)

## Sprint 3 — Communication & Safety
- (filled in when Sprint 3 code is done)

## Sprint 4 — Monitoring, Integration & Release
- (filled in when Sprint 4 code is done)

## Testing
- (black-box test evidence and UAT form results)
