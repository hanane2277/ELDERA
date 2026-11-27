# Short paper — outline (8 pages)

Template: `FYP2/templates_FYP2/short paper.doc` (IEEE conference style, A4, two columns; styles `paper title`, `Author`,
`Affiliation`, `Abstract`, `Heading 1`, `Heading 2`, `Body Text`, `figure caption`, `table head`, `references`).
The paper is generated on a copy of the template so that its fonts and spacing stay exactly as given.
Output: `FYP2/FYP2_documents/ELDERA_Short_Paper.docx` (+ PDF).

Target: about 4,600 words + 8 figures + 4 tables ≈ 8 pages.

**Title:** Design and Implementation of a Smart Elder Care Mobile Application with Rule-Based AI Caregiver
Recommendation and Wellbeing Insight

**Author block:** Hanane Mohsen Molla Mirzaie (+ supervisor? — ask the student), Dept. of Software Engineering,
Qaiwan International University, Sulaymaniyah, Iraq.

| # | Section | Content (source) | Words | Figures / tables |
|---|---|---|---|---|
| — | Abstract + Keywords | problem, solution, method (Scrum), AI parts, results (tests, UAT/SUS) | 200 | — |
| I | Introduction | background, problem statement (5 problems), aim, objectives, contribution (Thesis Ch 1) | 550 | — |
| II | Literature Review | existing apps (Honor, Papa, CareZone, MyTherapy), comparison table, rule-based vs ML, real-time tech (Ch 2) | 700 | Table I comparison |
| III | Methodology | Scrum, survey of 30 participants, 4 Sprints, tools (Ch 3) | 500 | Fig. 1 survey chart, Table II sprints |
| IV | Requirements and Design | actors and 28 use cases, three-tier architecture, ERD (16 tables) (Ch 4, SRS/SDD v2.0) | 650 | Fig. 2 use case, Fig. 3 architecture, Fig. 4 ERD |
| V | AI Components | recommendation: filter (available, 10 km) + weights 42.86/35.71/21.43, Top-5, auto-reassign; wellbeing: 5 factors 30/25/15/15/15, levels, no-news alert, explainable reasons | 650 | Table III weights, Fig. 5 wellbeing flow |
| VI | Implementation | Kotlin/Compose MVVM, Node/Express, MySQL, Socket.IO + FCM, offline reminders + SMS, read-aloud, Railway deployment | 550 | Fig. 6 screens (elderly), Fig. 7 screens (family/caregiver) |
| VII | Testing and Results | 261 backend tests, Android unit tests, EP/BVA 88/88, UAT with real users: task success, SUS score (**real CSV needed**) | 550 | Table IV UAT/SUS, Fig. 8 SUS chart |
| VIII | Conclusion and Future Work | objectives met, limitations, future work (multi-language, video calls, payments, fall detection) | 300 | — |
| — | References | 15–20 IEEE-numbered references (from the thesis reference list) | — | — |

Open items: UAT responses (CSV) for Section VII; supervisor name for the author block.
