# User Acceptance Testing (UAT) plan: ELDERA

## 1. Purpose
Check with real people from each user group that ELDERA meets their needs and is easy to use. Each participant installs
the real APK on their own phone, does the tasks below without help, and answers a short questionnaire. The results go
into the STD (UAT section) and Chapter 5/6 of the thesis.

## 2. Participants (minimum 6, recommended 8–10)
| Group | Number | Who |
|---|---|---|
| Elderly user | 2–3 | people aged 60+ (a grandparent, a neighbour); a relative may hold the phone but must not do the task for them |
| Family member | 2–3 | adult children or grandchildren of an elderly person |
| Caregiver | 1–2 | someone with care experience (nurse, home carer) or a student role-playing one |
| Supervisor / examiner (optional) | 1 | any role |

Write a participant code (P1, P2, …), group, age range and phone model; **no names** are needed in the report.

## 3. Setup (done by the student before each session)
1. Send `dist/ELDERA-1.0.4.apk` (Telegram/WhatsApp) and install it on the participant's phone.
2. The participant **creates their own account** in the app (this is task 1). Caregiver accounts must be approved by the
   administrator: the student approves them in the app's Administrator Panel during the session.
3. For family and caregiver tasks the participants are paired with an elderly participant (or with the demo elderly
   account `zahra.a`), so linking, requests and SOS have someone on the other side.
4. Keep a timer and this sheet ready. Do not explain the screens; only read the task.

## 4. Tasks and success criteria
Mark each task: **S** = done without help, **H** = done with a hint, **F** = not done. Note the time and any problem.

### Elderly user
| # | Task (read to the participant) | Success criterion | Use case |
|---|---|---|---|
| E1 | Create an account as an elderly user and log in. | Dashboard with the participant's name | UC001, UC002 |
| E2 | Tell the app how you feel today. | Mood chosen, "Thank you" shown | CR-35 |
| E3 | Ask for someone to help you clean your home tomorrow morning for one hour, and choose a caregiver. | Request "Waiting for caregiver" | UC005, UC007 |
| E4 | Add your medicine "Vitamin D, 1 capsule" for this evening. | Medicine in the list with the time | UC023 |
| E5 | Record your blood pressure 125 over 80. | Reading shown as Normal | CR-41 |
| E6 | Accept your family member's request to follow your care. | Relative shown in My Family | UC024 |
| E7 | Send a message to your family member. | Message shown in the chat | UC011 |
| E8 | Imagine you need help: send an emergency alert, then cancel it because you are safe. | "Your alert was cancelled" | UC003 |
| E9 | Use the speaker button to hear what "Medication" does. | The phone reads the row aloud | CR-23 |

### Family member
| # | Task | Success criterion | Use case |
|---|---|---|---|
| F1 | Create an account as a family member. | Family dashboard | UC001 |
| F2 | Link your account to your elderly relative (by their username or phone). | "Waiting for their answer" | UC018 |
| F3 | After they accept, open their page: how do they feel today, and did they take their medicines? | Participant reads the mood and "Medicines today" | UC008, CR-35 |
| F4 | Find the wellbeing score and say why it is that number. | Participant names at least one reason | CR-39 |
| F5 | When the emergency alert arrives (E8), open it and find where your relative is. | Alert page opened, address read | UC003 |
| F6 | Reply to your relative's message. | Message sent | UC011 |

### Caregiver
| # | Task | Success criterion | Use case |
|---|---|---|---|
| C1 | Create a caregiver account; after approval, turn on your availability. | "You are available" | UC001, UC019, UC010 |
| C2 | Accept the new request from the elderly participant (E3). | "Caregiver confirmed" | UC009 |
| C3 | Start the service, then mark it as completed. | Status "Completed" | UC021 |
| C4 | Look at the medicines of the person you care for. | Medicines list opened | UC004 |

### After C3 (elderly or family)
| # | Task | Success criterion | Use case |
|---|---|---|---|
| R1 | Rate the caregiver with stars. | "Thank you for your rating" | UC022, CR-38 |

## 5. Questionnaire (after the tasks)
**Part A — System Usability Scale (SUS)**, 1 = strongly disagree … 5 = strongly agree:
1. I think that I would like to use this app frequently.
2. I found the app unnecessarily complex.
3. I thought the app was easy to use.
4. I think that I would need the support of a technical person to be able to use this app.
5. I found the various functions in this app were well integrated.
6. I thought there was too much inconsistency in this app.
7. I would imagine that most people would learn to use this app very quickly.
8. I found the app very cumbersome to use.
9. I felt very confident using the app.
10. I needed to learn a lot of things before I could get going with this app.

SUS score = ((sum of (odd items − 1)) + (sum of (5 − even items))) × 2.5 → 0–100; **68 or more = above average**.

**Part B — ELDERA questions** (1–5):
11. The text and buttons were large and clear enough for me.
12. The pictures, icons and the speaker button helped me understand what to do.
13. I would feel safer (or my relative would be safer) with the emergency button and the family alerts.
14. The wellbeing score and its reasons were easy to understand. *(family members)*

**Part C — open questions:** What did you like most? What was difficult or confusing? What is missing?

## 6. Acceptance criteria
- At least **80 %** of all tasks done without help (S), and every task done by at least one participant of its group.
- Average SUS score **≥ 68**.
- No task fails because of a defect. Every defect found is fixed (and recorded in CHANGES.md) or listed as a limitation.

## 7. Results (fill in)
| Participant | Group | Age range | Phone | Tasks S / H / F | SUS | Main comment |
|---|---|---|---|---|---|---|
| P1 | | | | | | |
| P2 | | | | | | |
| P3 | | | | | | |
| P4 | | | | | | |
| P5 | | | | | | |
| P6 | | | | | | |

Defects found during UAT:
| # | Participant | Task | What happened | Fix / decision |
|---|---|---|---|---|
| | | | | |
