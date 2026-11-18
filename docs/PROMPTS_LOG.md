# Prompts & AI-assistance log (for Appendix E / Appendix 1 "List of Prompts Used")

AI tool: **Claude Code (Anthropic)**, used as a development assistant inside the project repository.
Each entry: date · what the student asked (prompt summary) · what was produced · how it was verified.
The student reviewed, tested and approved every step before the next one started.

| # | Date | Prompt (summary) | Output | Verification |
|---|---|---|---|---|
| 1 | 18 Nov 2026 | "Read all FYP1 documents and the FYP2 templates. Summarise the project (aim, users, features, technologies), list what FYP2 adds, list every ambiguity or inconsistency between the files, and ask the questions needed before building. Do not write code." | Project summary; FYP1→FYP2 comparison; list of 17 design inconsistencies and 10 documentation errors; 22 clarification questions | Student answered all 22 questions and confirmed decisions |
| 2 | 18 Nov 2026 | "Apply my answers: check that all required tools are installed, create a separate Git repository, record design changes in CHANGES.md, and build a detailed PSM 2 Gantt chart (1 Oct – 10 Dec)." | Tool inventory (Android Studio, SDK 37, emulator/WHPX, JDK 21, Node 24, Docker, Git); repository; `CHANGES.md` (CR-01–CR-11, UC021–UC024); `ELDERA_PSM2_Gantt.xlsx` (official Gantt + day-by-day plan); screenshot checklist | Student reviewed the decisions, confirmed SOS recipients, approved starting Sprint 1 |
| 3 | 18 Nov 2026 | "Sprint 1, part 1: build the MySQL database with Docker Compose including all CHANGES.md changes and an Admin seed; write and run tests; commit; tell me which screenshots to take." | `docker-compose.yml`, `database/init/01_schema.sql` (12 tables), `02_seed_admin.sql` (bcrypt cost 12), `database/tests/run_db_tests.sh` (30 tests) | 30 automated database tests (structure, constraints, seed, foreign keys) — see results in the Sprint 1 report |
| 4 | 18 Nov 2026 | "Start the backend: Node.js + Express with JWT, password hashing and RBAC for Sprint 1 (Auth, Profile, Manage Users, Approve Caregiver). Write and run tests, fix errors, record design differences, commit, tell me which screenshots to take." | Layered Express 5 API (routes / services / repositories), 15 endpoints, zod validation, bcrypt, JWT, RBAC middleware, login rate limiting; `API.md`; Postman collection | 78 automated Jest + Supertest tests on a separate test database (all passing, 95 % statement coverage); `npm audit` found a high-severity issue in zod 3 → upgraded to zod 4 and re-tested; manual smoke test of `/api/health` and admin login |

## Effective-prompt notes (for the Appendix 1 rubric)
- Prompts stated **context** (FYP1 documents, templates), **constraints** (no code yet, Persian answers with English technical terms) and **expected output** (summary, comparison, list of inconsistencies, questions).
- Implementation prompts were **scoped to one increment** and required **tests, a commit and a stop for review** before continuing — mirrors Scrum sprint reviews.
