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
| GET | `/users/me/notifications/unread-count` | any | UC017 | `{ unread }` (badge on the bell) |
| POST | `/users/me/notifications/read` | any | UC017 | Mark all my notifications as read |
| POST · DELETE | `/users/me/devices` | any | UC017 | `{ "token" }` — register / remove this phone's FCM token (CR-11) |
| POST | `/sos` | elderly | UC003 | `{ latitude?, longitude?, address? }` → 201 `{ alert, recipients, message }`; while an alert is active → 200 with the same alert (`alreadyActive: true`) |
| GET | `/sos/active` | elderly, caregiver, family | UC003 | Elderly: own active alert. Helpers: active alerts they were told about |
| GET | `/sos/:id` | elderly (owner), helpers told | UC003 | Alert + `recipients` (helpers also see phone number and medical notes) |
| POST | `/sos/:id/cancel` | elderly (owner) | UC003 AF2 | False alarm → `cancelled`; everybody told gets "is safe" |
| POST | `/sos/:id/resolve` | caregiver, family told | UC003 | "Mark as handled" → `resolved` |
| GET | `/medications` | elderly, family, caregiver | UC023 | Active medicines with `times`. Family / caregiver add `?elderlyId=` |
| POST | `/medications` | elderly, approved family, caregiver with an active request | UC023 | `{ elderlyId?, name, dosage, instructions?, times: ["08:00", …] }` (1–6 times, 24-hour) |
| PUT · DELETE | `/medications/:id` | same | UC023 | Change (times that stay keep their history) / remove (soft delete) |
| POST | `/medications/logs` | elderly | UC004 | `{ scheduleId, scheduledFor, status: taken|missed, reminderCount, snoozeCount }` — safe to send twice; a new "missed" tells the family |
| GET | `/medications/history` | as GET /medications | UC004 | Dose results of the last `days` (1–31, default 7) |
| GET | `/chat/contacts` | elderly, approved caregiver, family | UC011 | People I may chat with (CR-09), last message, unread count |
| GET | `/chat/:userId/messages` | same | UC011 | Conversation (`before`, `limit` ≤ 100); marks their messages as read |
| POST | `/chat/:userId/messages` | same | UC011 | `{ content }` (1–1000 characters) |
| POST | `/chat/:userId/read` | same | UC011 | Mark their messages as read |

| POST | `/links` | family | UC018 | `{ identifier, relationship }` — identifier = the elderly user's email, phone or username → 201 `pending`; 404 not found; 409 `ALREADY_LINKED` / `LINK_PENDING` |
| GET | `/links` | family, elderly | UC018, UC024 | Family: my relatives (any status). Elderly: waiting requests and linked family |
| POST | `/links/:id/answer` | elderly | UC024 | `{ decision: approved | rejected }` — the family member is told |
| DELETE | `/links/:id` | family, elderly | CR-08 | End a link or withdraw a request |
| GET | `/family/elderly/:id/overview` | approved family | UC008 | Active SOS, today's doses, next request, updates of the last 14 days |
| GET | `/admin/requests` | admin | UC020 | `status`, `requestType`, `search`, `page`, `pageSize` (≤ 100) → `{ requests, pagination, counts }` |

### Real time (Socket.IO, same port, CR-09 / CR-11)
Connect with `io("http://<host>:3000", { auth: { token: "<JWT>" } })`. Server → phone events: `notification`
(`{ notificationId?, type, title, message, relatedId }`), `chat:message`, `chat:read` (`{ readerId }`), `medications:changed`.
Phone → server: `chat:send` `{ to, content }` with acknowledgement `{ ok, message | error }`.
Every notification is also stored (in-app list) and, once `FCM_SERVICE_ACCOUNT` is set, sent as an FCM data message.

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
