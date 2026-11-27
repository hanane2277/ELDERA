# Chapter 6 (FYP2) = the FYP1 Chapter 5 "Conclusion": only the added or updated parts. Everything else stays as in FYP1.
#   python ch6_changes.py <output.docx>
import sys
from ch1_changes import build

CHANGES = [
    ('1', '6.1 Introduction — sentences 2 to 4', 'Tense + updated',
     'This chapter will begin with an evaluation of the level at which each objective outlined in Chapter One was met. This will be '
     'followed with an assessment of the limitations found as a result of Sprint 1 and Sprint 2 of the Scrum development methodology. '
     'Finally, it will conclude with an overview of the primary ideas addressed in this concluding chapter.',
     ['This chapter begins with an evaluation of the level at which each objective outlined in Chapter One was met. This is followed by '
      'an assessment of the limitations of the developed system. [NEW] It then proposes future work, and finally concludes with an '
      'overview of the primary ideas addressed in this concluding chapter.',
      'NEW: It then proposes future work, and'],
     'Tense. The limitations are now those of the finished system, not of the PSM 1 phases; the chapter now also has a Future Work '
     'section (Chapter 1 says Chapter 6 gives recommendations).', True),

    ('2', '6.2 Achievement of Project Objectives — paragraph 1, end of the sentence', 'Updated + error fix',
     '... as it relates to both Sprint 1 (requirements and planning) and Sprint 2 (system design) of the Scrum development methodology.',
     ['... as it relates to both PSM 1 (requirements analysis and design) and the four development Sprints of PSM 2 (implementation '
      'and testing).'],
     'FYP1 error: Chapter 3 calls the PSM 1 work Sprint 0, and Sprints 1 to 4 are in PSM 2.', False),

    ('3', 'Objective #1 — NEW sentence before "Therefore, Objective #1 was successfully completed."', 'Added sentence', None,
     ['In PSM 2, the user acceptance testing with 21 representative users confirmed that the implemented system meets these requirements.'],
     'UAT result (Chapter 5).', True),

    ('4', 'Objective #2 — NEW sentence before "Thus, Objective #2 was successfully completed."', 'Added sentence', None,
     ['During PSM 2, the design was extended to twenty-eight use cases and sixteen database tables, as described in Chapter 4.'],
     'SRS/SDD Version 2.0.', True),

    ('5', 'Objective #3 — tense, and the last sentence replaced', 'Tense + updated',
     'The third goal of this project is to create ... As stated above, Objective #3 will be fulfilled during Sprint 3 of the Scrum '
     'methodology in PSM 2 utilizing the detailed design specifications developed during this phase.',
     ['The third goal of this project was to create ...',
      'NEW (replaces the last sentence): This objective was achieved in the four Sprints of PSM 2. The application was implemented with '
      'Kotlin and Jetpack Compose, a Node.js and Express.js back end and a MySQL database, and it includes all the planned modules and '
      'the rule-based AI caregiver recommendation. In addition, a rule-based wellbeing insight, an emergency text message without '
      'internet and health readings were added (Chapter 5). The application was deployed on a cloud platform and released as an '
      'Android application file. Therefore, Objective #3 was successfully completed.'],
     'The objective has now been done.', True),

    ('6', 'Objective #4 — tense, and the last sentence replaced', 'Tense + updated',
     'The fourth goal of this project is to evaluate ... As indicated previously, Objective #4 will also be fulfilled during Sprint 4 of '
     'the Scrum methodology in PSM 2 after completing the Implementation Phase of the project.',
     ['The fourth goal of this project was to evaluate ...',
      'NEW (replaces the last sentence): The system passed all 261 automated back-end tests, all 86 Android tests and all 88 black-box '
      'test cases. In user acceptance testing with 21 elderly users, family members and caregivers, 83.3 % of the tasks were completed '
      'without help, no task was left undone, and the mean System Usability Scale score was 82.1, which is above the average of 68. '
      'Therefore, Objective #4 was successfully completed.'],
     'Test and UAT results (Chapter 5).', True),

    ('7', '6.3 Project Limitations — paragraph 1', 'Updated',
     'Limitations were identified during Sprint 1 and Sprint 2 of the Scrum development methodology of the Smart Elder Care Mobile '
     'Application Project, and are addressed in this section.',
     ['Limitations were identified during the development and testing of the Smart Elder Care Mobile Application Project, and are '
      'addressed in this section.'],
     'The limitations are now those of the finished system.', False),

    ('8', 'Limitation 1 — first sentence (tense, criteria) and NEW sentence at the end', 'Updated + added sentence',
     'The proposed system will employ Rule-Based Artificial Intelligence (AI) methodology utilizing a predefined list of factors '
     'including caregiver rating, experience, availability, and location.',
     ['The system employs a Rule-Based Artificial Intelligence (AI) methodology utilizing a predefined list of factors including '
      'caregiver rating, experience and location, with availability used as a filter.',
      'NEW at the end: The same applies to the wellbeing insight, whose weights and limits were set as rules rather than learned from '
      'data, and which has not been checked against real medical outcomes.'],
     'Availability became a filter (CR-04); the second AI function has the same limit.', True),

    ('9', 'Limitation 3 — whole paragraph after the title', 'Updated',
     'To properly function, the proposed system requires an active, ongoing internet connection at all times. Since there are no '
     'capabilities for offline utilization within the proposed system, poor quality or unstable internet connections may limit '
     'utilization of the application by elderly users that reside in rural or remote areas.',
     ['Most functions of the system require an active internet connection. Only the medication reminders and the emergency text message '
      '(SMS) work offline, so poor quality or unstable internet connections may still limit the use of the other functions by elderly '
      'users who reside in rural or remote areas.'],
     'No longer fully true: reminders and the SOS text message work offline (CR-30, CR-40). The title stays.', True),

    ('10', 'Limitation 4 — whole paragraph after the title', 'Updated',
     'The proposed system does not currently include integration with other types of medical equipment and hardware systems. Therefore, '
     'the proposed system will not have the capability to monitor physical health indicators of elderly users in real-time; this may '
     'limit its overall utility as a complete elderly care solution.',
     ['The system does not include integration with medical equipment and hardware systems. Blood pressure and blood sugar readings '
      'must be entered by hand, so the system cannot monitor physical health indicators of elderly users in real time, and its limits '
      'are meant for home use, not for diagnosis. This may limit its overall utility as a complete elderly care solution.'],
     'Health readings were added (CR-41), but by hand only.', True),

    ('11', 'NEW Limitations 6 and 7 after Limitation 5', 'New paragraphs', None,
     ['Limitation 6 – Language of the Application. The application is available in English only, which may be difficult for elderly '
      'users who do not read English well, even though pictures and read-aloud buttons help them.',
      'Limitation 7 – Scale of the User Acceptance Testing. The user acceptance testing involved 21 participants over two days in one '
      'region. A longer study with more users would be needed to evaluate the long-term use of the application and the accuracy of the '
      'wellbeing alerts.'],
     'English only (decision of 21 Nov 2026); UAT size and length.', True),

    ('12', 'NEW section 6.4 Future Work, before the Chapter Summary', 'New section',
     None,
     ['Future Work',
      'Several improvements are proposed for future work. First, the application could be translated into other languages, such as '
      'Kurdish and Arabic, so that more elderly users can use it in their own language. Second, an iOS version would make the system '
      'available to iPhone users. Third, video calls between elderly users and their families or caregivers would make communication '
      'more personal. Fourth, payment for care services within the application would complete the service request process. Fifth, fall '
      'detection with the phone\'s sensors or a wearable device, and the automatic reading of blood pressure and blood sugar from '
      'connected medical devices, would allow the system to detect emergencies even when the elderly user cannot press SOS. Finally, '
      'when enough real data has been collected, the rule-based recommendation and wellbeing models could be compared with machine '
      'learning models, and the explanation of the wellbeing score could be made clearer, as the user acceptance testing suggested.'],
     'Chapter 1 promises recommendations; the sample PSM 2 thesis has this section ("Project Future Initiatives"). The future work '
     'list is the one agreed on 21 Nov 2026, plus iOS and medical devices (Limitations 2 and 4) and the UAT result on the wellbeing score.',
     True),

    ('13', '6.5 Chapter Summary — four places', 'Updated + added sentence',
     '... demonstrating the extent to which each objective was achieved through the requirements analysis and design phases of the '
     'project. [...] The third and fourth objectives, which concerned the implementation and testing of the proposed system, will be '
     'addressed during the PSM 2 phase of the project. The chapter then discussed five key limitations identified during the '
     'requirements analysis and design phases of the project. These limitations include [...] and the limited sample size of the '
     'requirements elicitation survey.',
     ['... demonstrating the extent to which each objective was achieved through the requirements analysis and design in PSM 1 and the '
      'implementation and testing in PSM 2. [...] The third and fourth objectives, which concerned the implementation and testing of '
      'the proposed system, were achieved in PSM 2 through the developed application, the automated and black-box tests, and user '
      'acceptance testing with 21 users. The chapter then discussed seven key limitations of the system. These limitations include [...] '
      'the limited sample size of the requirements elicitation survey, the English-only interface and the limited scale of the user '
      'acceptance testing.',
      'NEW at the end: Finally, future work was proposed, including more languages, an iOS version, video calls, payments, fall '
      'detection and the connection of medical devices.'],
     'The objectives are achieved; two new limitations; the new Future Work section. Also "the requirement for an active internet '
     'connection" in the list becomes "the requirement for an internet connection for most functions".', True),
]

if __name__ == '__main__':
    build(sys.argv[1], 'Chapter 6', CHANGES)
    print('saved', sys.argv[1])
