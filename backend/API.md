# ELDERA REST API — Sprint 1

Base URL (development): `http://localhost:3000/api` · from the Android emulator: `http://127.0.0.1:3000/api` through `adb reverse` (CR-17)

All responses are JSON. Errors always look like:

```json
{ "error": { "code": "VALIDATION_ERROR", "message": "Email address is not valid",
             "details": [ { "field": "email", "message": "Email address is not valid" } ] } }
```

Protected endpoints need the header `Authorization: Bearer <token>` (token from login, valid 7 days).

| Error code | HTTP | Meaning |
|---|---|---|
| `VALIDATION_ERROR` | 400 | Input failed validation (`details` lists every field) |
| `UNAUTHORIZED` | 401 | Missing / invalid / expired token |
| `INVALID_CREDENTIALS` | 401 | Wrong login details or password (same message for every case) |
| `FORBIDDEN` | 403 | Role not allowed (RBAC) |
| `ACCOUNT_DEACTIVATED` | 403 | Account deactivated by admin |
| `NOT_FOUND` | 404 | Resource / route not found |
| `EMAIL_TAKEN`, `USERNAME_TAKEN`, `PHONE_TAKEN`, `ALREADY_DECIDED`, `INVALID_STATE`, `ALREADY_RATED` | 409 | Conflict (`details` names the field; `INVALID_STATE` = the request is not in a state that allows this action) |
| `TOO_MANY_ATTEMPTS` | 429 | More than 10 login / reset attempts in 15 min from one IP |
| `TOO_MANY_CODES` | 429 | More than 5 reset codes for one account in an hour |

## Endpoints

| Method | Path | Role | Use case | Description |
|---|---|---|---|---|
| GET | `/health` | public | — | API + database status |
| POST | `/auth/register` | public | UC001 | Register elderly / caregiver / family (no token returned) |
| POST | `/auth/login` | public | UC002 | `{ identifier, password }` — identifier = email, phone number or username (CR-25). Returns `{ token, user }` |
| POST | `/auth/forgot-password` | public | UC002 AF | `{ identifier }` — e-mails a 6-digit code (CR-26). Same answer whether or not the account exists |
| POST | `/auth/reset-password` | public | UC002 AF | `{ identifier, code, newPassword, confirmNewPassword }` — sets the new password |
| GET | `/auth/me` | any | UC002 | Current user (restore session) |
| GET | `/users/me` | any | UC014 | My profile |
| PUT | `/users/me` | any | UC014 | Update my profile (only fields allowed for my role) |
| PUT | `/users/me/password` | any | UC014 | Change password |
| GET | `/users/me/notifications` | any | UC017 | My in-app notifications |
| GET | `/admin/users` | admin | UC010 | List users: `userType`, `approvalStatus`, `isActive`, `search`, `page`, `pageSize` |
| GET | `/admin/users/:id` | admin | UC010 | User details |
| PUT | `/admin/users/:id` | admin | UC010 | Edit user (not admins); may also change `email` and `username` |
| PATCH | `/admin/users/:id/deactivate` | admin | UC010 | Deactivate (soft delete) |
| PATCH | `/admin/users/:id/activate` | admin | UC010 | Re-activate |
| GET | `/admin/caregivers/pending` | admin | UC019 | Caregivers waiting for approval |
| PATCH | `/admin/caregivers/:id/approval` | admin | UC019 | `{ "decision": "approved" | "rejected", "reason"? }` — notifies the caregiver |
| POST | `/requests` | elderly | UC005, UC006, UC007 | Create a request (`requestType`, `serviceCategory` or `activity`, `scheduledAt`, `durationMinutes`, `address`, `latitude`, `longitude`, `description?`). Returns `{ request, recommendations (Top-5), message }` |
| GET | `/requests` | elderly, caregiver | UC012, UC021 | Elderly: my requests. Caregiver: requests I accepted (schedule) |
| GET | `/requests/offers` | approved caregiver | UC009 | Requests waiting for my answer (with `offer.distanceKm`, `offer.respondBy`) |
| GET | `/requests/:id` | owner, caregiver involved, admin | UC012 | Details (+ `recommendations` for the owner, `offer` for an offered caregiver) |
| GET | `/requests/:id/recommendations` | elderly (owner) | UC007 | Stored Top-5 with each `offerStatus` |
| POST | `/requests/:id/recommendations` | elderly (owner) | UC007 AF1 | Search again (only while `pending`) |
| POST | `/requests/:id/select` | elderly (owner) | UC005 | `{ "caregiverId" }` → `recommended`, offered to that caregiver |
| POST | `/requests/:id/cancel` | elderly (owner) | UC013 | Allowed while `pending`, `recommended`, `assigned` (CR-03) |
| POST | `/requests/:id/rating` | elderly (owner) | UC022 | `{ "stars": 1-5, "comment"? }` once, after `completed` |
| POST | `/requests/:id/accept` · `/decline` | offered caregiver | UC009 | Accept → `assigned`; decline → forwarded to the next caregiver (CR-02) |
| POST | `/requests/:id/start` · `/complete` | assigned caregiver | UC021 | `assigned` → `in_progress` → `completed` |
| PUT | `/caregivers/me/availability` | approved caregiver | CR-04 | `{ "isAvailable", "latitude"?, "longitude"? }` (location needed to turn on) |

## Validation rules
- **name** 2–100 chars · **email** valid, ≤ 100, stored lower-case, unique
- **username** 3–30 chars, letters / digits / "." / "_", starts with a letter, stored lower-case, unique (CR-25)
- **Required at registration (CR-27):** `address` for every role; elderly → `medicalNotes`, `emergencyContactPhone` (only `emergencyContactName` is optional); caregiver → `experienceYears`, `specialization`. These cannot be emptied later.
- **reset code** exactly 6 digits, valid 15 min, single use, max 5 wrong guesses
- **password** 8–72 chars, ≥ 1 letter and ≥ 1 digit; `confirmPassword` must match
- **phoneNumber** 7–15 digits (spaces, dashes, brackets removed; optional leading `+`), unique
- **userType** `elderly` | `caregiver` | `family` (admin cannot register)
- **latitude** −90…90 and **longitude** −180…180, always together
- **experienceYears** whole number 0–60 (caregiver only)
- Role-specific fields: elderly → `medicalNotes`, `emergencyContactName`, `emergencyContactPhone`; caregiver → `experienceYears`, `specialization`
