# Black-box test results: Equivalence Partitioning and Boundary Value Analysis

Produced by `backend/tests/blackbox/ep-bva.js` on 2026-11-21 21:49 UTC against the real API
(Express + MySQL, separate `eldera_test` database). "Actual" is the HTTP status (or the class / level) the system really
returned. EP = one representative of a valid or invalid input class; BVA = values on and just outside each limit.

**Result: 88 of 88 test cases passed.**

| ID | Use case | Technique | Input | Expected | Actual | Result |
|---|---|---|---|---|---|---|
| BB-01 | UC001 Register | BVA (min-1) | Name with 1 character | 400 | 400 | Pass |
| BB-02 | UC001 Register | BVA (min) | Name with 2 characters | 201 | 201 | Pass |
| BB-03 | UC001 Register | BVA (max) | Name with 100 characters | 201 | 201 | Pass |
| BB-04 | UC001 Register | BVA (max+1) | Name with 101 characters | 400 | 400 | Pass |
| BB-05 | UC001 Register | BVA (min-1) | Password with 7 characters "Abcdef1" | 400 | 400 | Pass |
| BB-06 | UC001 Register | BVA (min) | Password with 8 characters "Abcdefg1" | 201 | 201 | Pass |
| BB-07 | UC001 Register | BVA (max) | Password with 72 characters | 201 | 201 | Pass |
| BB-08 | UC001 Register | BVA (max+1) | Password with 73 characters | 400 | 400 | Pass |
| BB-09 | UC001 Register | EP (invalid class) | Password without a digit "Abcdefgh" | 400 | 400 | Pass |
| BB-10 | UC001 Register | EP (invalid class) | Password without a letter "12345678" | 400 | 400 | Pass |
| BB-11 | UC001 Register | EP (invalid class) | Confirm password different | 400 | 400 | Pass |
| BB-12 | UC001 Register | BVA (min-1) | Username with 2 characters "ab" | 400 | 400 | Pass |
| BB-13 | UC001 Register | BVA (min) | Username with 3 characters "abc" | 201 | 201 | Pass |
| BB-14 | UC001 Register | BVA (max) | Username with 30 characters | 201 | 201 | Pass |
| BB-15 | UC001 Register | BVA (max+1) | Username with 31 characters | 400 | 400 | Pass |
| BB-16 | UC001 Register | EP (invalid class) | Username starting with a digit "1zahra" | 400 | 400 | Pass |
| BB-17 | UC001 Register | BVA (min-1) | Phone with 6 digits | 400 | 400 | Pass |
| BB-18 | UC001 Register | BVA (min) | Phone with 7 digits | 201 | 201 | Pass |
| BB-19 | UC001 Register | BVA (max) | Phone with 15 digits | 201 | 201 | Pass |
| BB-20 | UC001 Register | BVA (max+1) | Phone with 16 digits | 400 | 400 | Pass |
| BB-21 | UC001 Register | EP (invalid class) | Email without "@" ("zahra.mail.com") | 400 | 400 | Pass |
| BB-22 | UC001 Register | EP (invalid class) | Email already used | 409 | 409 | Pass |
| BB-23 | UC001 Register | EP (invalid class) | Role "admin" (not allowed to self-register) | 400 | 400 | Pass |
| BB-24 | UC001 Register | BVA (min-1) | Caregiver experience -1 years | 400 | 400 | Pass |
| BB-25 | UC001 Register | BVA (min) | Caregiver experience 0 years | 201 | 201 | Pass |
| BB-26 | UC001 Register | BVA (max) | Caregiver experience 60 years | 201 | 201 | Pass |
| BB-27 | UC001 Register | BVA (max+1) | Caregiver experience 61 years | 400 | 400 | Pass |
| BB-28 | UC002 Login | EP (valid class) | Correct email + password | 200 | 200 | Pass |
| BB-29 | UC002 Login | EP (valid class) | Correct phone number + password | 200 | 200 | Pass |
| BB-30 | UC002 Login | EP (valid class) | Correct username + password | 200 | 200 | Pass |
| BB-31 | UC002 Login | EP (invalid class) | Correct username + wrong password | 401 | 401 | Pass |
| BB-32 | UC002 Login | EP (invalid class) | Unknown username | 401 | 401 | Pass |
| BB-33 | UC002 Login | EP (invalid class) | Empty identifier | 400 | 400 | Pass |
| BB-34 | UC005 Request service | BVA (min-1) | Duration 14 minutes | 400 | 400 | Pass |
| BB-35 | UC005 Request service | BVA (min) | Duration 15 minutes | 201 | 201 | Pass |
| BB-36 | UC005 Request service | BVA (max) | Duration 720 minutes (12 h) | 201 | 201 | Pass |
| BB-37 | UC005 Request service | BVA (max+1) | Duration 721 minutes | 400 | 400 | Pass |
| BB-38 | UC005 Request service | BVA (below min) | Time 14 minutes from now | 400 | 400 | Pass |
| BB-39 | UC005 Request service | BVA (just above min) | Time 16 minutes from now | 201 | 201 | Pass |
| BB-40 | UC005 Request service | BVA (just below max) | Time 59 days ahead | 201 | 201 | Pass |
| BB-41 | UC005 Request service | BVA (above max) | Time 61 days ahead | 400 | 400 | Pass |
| BB-42 | UC005 Request service | BVA (min-1) | Address with 2 characters | 400 | 400 | Pass |
| BB-43 | UC005 Request service | BVA (min) | Address with 3 characters | 201 | 201 | Pass |
| BB-44 | UC005 Request service | EP (invalid class) | Unknown service type "gardening" | 400 | 400 | Pass |
| BB-45 | UC006 Companionship | EP (valid class) | Companionship "Tea and a chat" | 201 | 201 | Pass |
| BB-46 | UC022 Rate caregiver | BVA (min-1) | 0 stars | 400 | 400 | Pass |
| BB-47 | UC022 Rate caregiver | BVA (min) | 1 star | 200 | 200 | Pass |
| BB-48 | UC022 Rate caregiver | BVA (max) | 5 stars | 200 | 200 | Pass |
| BB-49 | UC022 Rate caregiver | BVA (max+1) | 6 stars | 400 | 400 | Pass |
| BB-50 | UC022 Rate caregiver | EP (invalid class) | 3.5 stars (not a whole number) | 400 | 400 | Pass |
| BB-51 | UC023 Add medicine | BVA (min-1) | Medicine name with 1 character | 400 | 400 | Pass |
| BB-52 | UC023 Add medicine | BVA (min) | Medicine name with 2 characters | 201 | 201 | Pass |
| BB-53 | UC023 Add medicine | BVA (max) | Dosage with 50 characters | 201 | 201 | Pass |
| BB-54 | UC023 Add medicine | BVA (max+1) | Dosage with 51 characters | 400 | 400 | Pass |
| BB-55 | UC023 Add medicine | BVA (min-1) | No time (0 times) | 400 | 400 | Pass |
| BB-56 | UC023 Add medicine | BVA (max) | 6 times a day | 201 | 201 | Pass |
| BB-57 | UC023 Add medicine | BVA (max+1) | 7 times a day | 400 | 400 | Pass |
| BB-58 | UC023 Add medicine | BVA (max) | Time "23:59" | 201 | 201 | Pass |
| BB-59 | UC023 Add medicine | BVA (max+1) | Time "24:00" | 400 | 400 | Pass |
| BB-60 | UC018 Link elderly | BVA (min-1) | Relationship with 1 character | 400 | 400 | Pass |
| BB-61 | UC018 Link elderly | BVA (max+1) | Relationship with 51 characters | 400 | 400 | Pass |
| BB-62 | UC018 Link elderly | EP (invalid class) | Unknown elderly user | 404 | 404 | Pass |
| BB-63 | UC018 Link elderly | BVA (min) + EP valid | Existing username, relationship "So" (2 characters) | 201 | 201 | Pass |
| BB-64 | UC011 Chat | EP (invalid class) | Empty message | 400 | 400 | Pass |
| BB-65 | UC011 Chat | BVA (max) | Message with 1000 characters | 201 | 201 | Pass |
| BB-66 | UC011 Chat | BVA (max+1) | Message with 1001 characters | 400 | 400 | Pass |
| BB-67 | UC003 SOS | BVA (max+1) | Latitude 91 | 400 | 400 | Pass |
| BB-68 | UC003 SOS | EP (invalid class) | Latitude without longitude | 400 | 400 | Pass |
| BB-69 | UC003 SOS | BVA (max) | Latitude 90, longitude 180 | 201 | 201 | Pass |
| BB-70 | CR-35 Mood check-in | EP (valid class) | Mood "not_well" | 200 | 200 | Pass |
| BB-71 | CR-35 Mood check-in | EP (invalid class) | Mood "happy" (not a choice) | 400 | 400 | Pass |
| BB-72 | CR-35 Mood check-in | EP (invalid class) | Date "21/11/2026" (wrong format) | 400 | 400 | Pass |
| BB-73 | CR-41 Health reading | BVA (min-1) | Systolic 49 mmHg | 400 | 400 | Pass |
| BB-74 | CR-41 Health reading | BVA (min) | Systolic 50 mmHg | 201 | 201 | Pass |
| BB-75 | CR-41 Health reading | BVA (max) | Systolic 260 mmHg | 201 | 201 | Pass |
| BB-76 | CR-41 Health reading | BVA (max+1) | Systolic 261 mmHg | 400 | 400 | Pass |
| BB-77 | CR-41 Health reading | EP (invalid class) | Top number not bigger than bottom (80/90) | 400 | 400 | Pass |
| BB-78 | CR-41 Health reading | BVA (min-1) | Blood sugar 19 mg/dL | 400 | 400 | Pass |
| BB-79 | CR-41 Health reading | BVA (max) | Blood sugar 600 mg/dL | 201 | 201 | Pass |
| BB-80 | CR-41 Health reading | BVA (max+1) | Blood sugar 601 mg/dL | 400 | 400 | Pass |
| BB-81 | CR-41 Reading class | BVA (just below high) | Blood pressure 139/89 → class | normal | normal | Pass |
| BB-82 | CR-41 Reading class | BVA (high limit) | Blood pressure 140/80 → class | high | high | Pass |
| BB-83 | CR-41 Reading class | BVA (low limit) | Blood pressure 89/70 → class | low | low | Pass |
| BB-84 | CR-41 Reading class | BVA (fasting high limit) | Fasting sugar 130 / 131 → classes | normal/high | normal/high | Pass |
| BB-85 | CR-39 Wellbeing | BVA (29 → low) | Score 29 (2 "Not well" days + 7/20 doses missed) | low | low | Pass |
| BB-86 | CR-39 Wellbeing | BVA (30 → medium) | Score 30 (3 "Not well" days) | medium | medium | Pass |
| BB-87 | CR-39 Wellbeing | BVA (55 → medium) | Score 55 (3 "Not well" days + all doses missed) | medium | medium | Pass |
| BB-88 | CR-39 Wellbeing | BVA (63 → high) | Score 63 (as above + 30 h without using the app) | high | high | Pass |
