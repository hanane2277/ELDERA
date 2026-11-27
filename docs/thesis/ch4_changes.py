# Chapter 4 (FYP2): only the added or updated parts of the FYP1 Chapter 4. Everything else stays exactly as in FYP1.
# Tables and diagrams are taken from SRS Version 2.0 and SDD Version 2.0 (docs/srs), so only the prose needs humanizing.
#   python ch4_changes.py <output.docx>
import os, sys
from ch1_changes import build

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'srs'))
from srs_usecases import USE_CASES as UC  # noqa: E402

# Descriptions (thesis row "Description") of the eight new use cases; the other rows come from SRS Version 2.0.
NEW_UC_DESC = {
    'UC021': 'This use case allows a caregiver to mark the start and the completion of an assigned service, so that the elderly user '
             'and the family know the progress of the care visit.',
    'UC022': 'This use case allows an elderly user or a linked family member to rate the caregiver from one to five stars after a '
             'completed service.',
    'UC023': 'This use case allows the elderly user, a linked family member or the assigned caregiver to add, edit and remove '
             'medicines with their daily reminder times.',
    'UC024': 'This use case allows an elderly user to accept or decline a family member\'s request to link to their profile.',
    'UC025': 'This use case allows an elderly user to answer the daily question "How do you feel today?" by choosing one of three faces.',
    'UC026': 'This use case allows a family member to view the rule-based wellbeing score of the elderly relative with its reasons, '
             'and describes the wellbeing and "no news" alerts sent by the system.',
    'UC027': 'This use case allows the elderly user, a linked family member or the assigned caregiver to record blood pressure and '
             'blood sugar readings.',
    'UC028': 'This use case allows a user who has forgotten the password to set a new one with a six-digit code sent by email.',
}

# FYP1 descriptions that no longer match the system (all other FYP1 descriptions stay word for word).
DESC_FIX = {
    'UC002': ('by authenticating with their email and password.', 'by authenticating with their email, phone number or username and password.'),
    'UC007': ('based on predefined criteria including availability, location, rating, and experience.',
              'based on predefined criteria: only available caregivers within 10 km are considered, and they are ranked by location, '
              'rating, and experience.'),
    'UC018': ('in order to monitor the elderly user\'s activity and care status',
              'in order to monitor the elderly user\'s activity and care status, after the elderly user approves the link'),
}

REWRITTEN = ['UC001', 'UC002', 'UC003', 'UC004', 'UC005', 'UC006', 'UC007', 'UC008', 'UC009', 'UC013', 'UC018']
EXTRA_LINES = ['UC010', 'UC011', 'UC014', 'UC015', 'UC017', 'UC019', 'UC020']
SD_REDRAWN = ['UC001', 'UC002', 'UC003', 'UC004', 'UC005', 'UC006', 'UC007', 'UC008', 'UC009', 'UC013', 'UC018']
AD_REDRAWN = ['UC001', 'UC002', 'UC003', 'UC004', 'UC005', 'UC006', 'UC007', 'UC008', 'UC009', 'UC018']

CHANGES = [
    ('1', '4.1 Introduction — first sentence, and NEW sentences at the END of the paragraph', 'Tense + added sentences',
     'This chapter will describe the requirements analysis and the design for the proposed Smart Elder Care Mobile Application.',
     ['This chapter describes the requirements analysis and the design for the proposed Smart Elder Care Mobile Application.',
      'NEW at the end: The requirements and the design were first produced during PSM 1 and were then updated during the four PSM 2 '
      'Sprints. The updated parts follow Version 2.0 of the Software Requirements Specification (SRS) and of the Software Design '
      'Description (SDD).'],
     'Past/present tense; the new sentences say that the chapter now shows the updated (FYP2) design.', True),

    ('2', '4.2.1 Functional Requirements — paragraph 2 ("The functional capabilities ...")', 'Tense + login + added sentence',
     '... detail how the proposed system will meet the needs ... shall have the ability to register and log onto the application using '
     'their username and password. A Role-Based Access Control (RBAC) system will be developed to limit ...',
     ['... detail how the proposed system meets the needs ... shall have the ability to register and log onto the application using '
      'their email address, phone number or username and their password. A Role-Based Access Control (RBAC) system was developed to limit ...',
      'NEW at the end: Users who forget their password can reset it with a six-digit code that is sent to their email address.'],
     'Tense; login by phone number or username (CR-25) and password reset (CR-26, UC028).', True),

    ('3', '4.2.1 Functional Requirements — paragraph 3 ("Elderly users shall have ...")', 'Tense + updated + added sentences',
     'Elderly users shall have the capability to enter service requests and companion requests. When a request is entered, the system '
     'will produce a list of eligible caregivers via a rule-based artificial intelligence (AI) algorithm. The eligibility criteria used by '
     'the AI algorithm include caregiver availability, proximity, ratings, and experience. Elderly users will then have the option to '
     'choose one of the suggested caregivers. At any point in time, elderly users may activate an emergency SOS alert. Upon activation of '
     'the SOS alert, the system will immediately issue emergency alerts to the designated caregivers and linked family members, while '
     'recording the date and time and geographic location of the alert. Medication reminders will be provided by the system which will '
     'automatically send reminders based upon an elderly user\'s pre-defined medication regimen. Should an elderly user fail to '
     'acknowledge a reminder, the system will re-send the reminder after a predetermined amount of time.',
     ['Elderly users shall have the capability to enter service requests and companion requests. When a request is entered, the system '
      'produces a list of eligible caregivers via a rule-based artificial intelligence (AI) algorithm. [NEW A] Elderly users then have '
      'the option to choose one of the suggested caregivers. [NEW B] At any point in time, elderly users may activate an emergency SOS '
      'alert [NEW C]. Upon activation of the SOS alert, the system immediately issues emergency alerts to the designated caregivers and '
      'linked family members, while recording the date and time and geographic location of the alert. [NEW D] Medication reminders are '
      'provided by the system, which automatically sends reminders based upon an elderly user\'s pre-defined medication regimen. [NEW E] '
      'Should an elderly user fail to acknowledge a reminder, the system re-sends the reminder after 15 minutes.',
      'NEW A (replaces "The eligibility criteria ... experience."): Only caregivers who are available and within 10 km of the elderly '
      'user are considered, and they are ranked by proximity, ratings, and experience.',
      'NEW B: If the chosen caregiver declines the request or does not answer within 30 minutes, the request is offered automatically '
      'to the next caregiver in the list. The caregiver marks the start and the end of the service, and the elderly user or a family '
      'member can then rate the caregiver.',
      'NEW C (end of the sentence): by holding the SOS button for three seconds',
      'NEW D: If there is no internet connection, the application sends a text message (SMS) with the location to the emergency contact instead.',
      'NEW E: The elderly user, a linked family member or the assigned caregiver can add and change the medicines and their daily '
      'reminder times, and the reminders ring on the phone even without internet.'],
     'Tense; availability became a filter (CR-04); auto-reassign, service progress and rating (CR-02, CR-28, CR-38); press-and-hold '
     'SOS (CR-36) and offline SMS (CR-40); medicines managed in the app and offline reminders (CR-07, CR-30); "a predetermined amount '
     'of time" is now known: 15 minutes.', True),

    ('4', '4.2.1 Functional Requirements — paragraph 4 ("Failure of an elderly user ...")', 'Tense',
     'Failure of an elderly user to acknowledge the second reminder will result in ... Family members will be able to observe ... A basic '
     'chat and messaging capability will exist ... the system will contain a real-time notification system ... An administrator panel '
     'will be provided ...',
     ['Failure of an elderly user to acknowledge the second reminder results in ... Family members are able to observe ... A basic chat '
      'and messaging capability exists ... the system contains a real-time notification system ... An administrator panel is provided ...'],
     'Present tense (five places). The FYP1 paragraph also starts with an extra space, which is removed.', False),

    ('5', '4.2.1 Functional Requirements — NEW paragraph after paragraph 4', 'New paragraph', None,
     ['During PSM 2, further functional requirements were added. A family member\'s link request must be approved by the elderly user '
      'before any information is shared. The elderly user can answer a daily mood question (Good, Okay or Not well), and the family is '
      'told when the answer is Not well. The elderly user, a family member or the caregiver can record blood pressure and blood sugar '
      'readings, and the family is notified when a reading is out of range. From these data, the system calculates a rule-based '
      'wellbeing score from 0 to 100 with a plain reason for each factor. It alerts the family when the level is Medium or High, and '
      'sends a "no news" alert when the elderly user has neither opened the application nor answered the mood question by 12:00.'],
     'The requirements added in PSM 2 (CR-08, CR-35, CR-39, CR-41; UC024 to UC027).', True),

    ('6', '4.2.2 Non-Functional Requirements — paragraph 1', 'Tense',
     'the quality attributes and operational constraints that will be required to be achieved',
     ['the quality attributes and operational constraints that are required to be achieved'], 'Present tense.', False),

    ('7', '4.2.2 Non-Functional Requirements — usability paragraph: punctuation, and NEW sentence at the end', 'Error fix + added sentence',
     'All text; icons and buttons must also be legible and capable of being used easily.',
     ['All text, icons and buttons must also be legible and capable of being used easily.',
      'NEW at the end: In PSM 2, every action used by the elderly user was also shown with a picture, the main screens can be read '
      'aloud, and the text colours meet the WCAG 2.1 AA contrast ratio.'],
     'FYP1 used a semicolon instead of a comma. New sentence: read-aloud, pictures, contrast (CR-21 to CR-37; SRS 3.5, 3.6).', True),

    ('8', '4.2.2 Non-Functional Requirements — performance paragraph, NEW sentence at the end', 'Added sentence', None,
     ['In addition, an SOS alert must reach the connected helpers within five seconds, and medication reminders must ring at the '
      'scheduled minute.'],
     'SRS 3.3 Performance Requirements (Version 2.0).', True),

    ('9', '4.2.2 Non-Functional Requirements — security paragraph, NEW sentence at the end', 'Added sentence', None,
     ['In the implemented system, passwords are hashed with bcrypt, repeated login attempts from one network are limited, and a family '
      'member can see an elderly user\'s information only after the elderly user has approved the link.'],
     'SRS 3.4 and 3.6 (Version 2.0).', True),

    ('10', '4.2.2 Non-Functional Requirements — compatibility paragraph, last sentence', 'Updated sentence',
     'The system will require an active internet connection to operate and will not allow for offline functionality.',
     ['The system requires an active internet connection for most functions; only the medication reminders and the emergency text '
      'message (SMS) also work offline. The application was tested on Android versions up to Android 17.'],
     'No longer true: reminders (CR-30) and the SOS text message (CR-40) work offline; tested up to API 37.', True),

    ('11', '4.3 Project Design — paragraph 1: last sentence (tense) and NEW sentence at the end', 'Tense + added sentence',
     '... and will be used as the base for developing the Smart Elder Care Mobile Application.',
     ['... and were used as the base for developing the Smart Elder Care Mobile Application.',
      'NEW at the end: During PSM 2 the design was updated to match the implemented system: eight use cases (UC021 to UC028) were '
      'added, eleven sequence diagrams and ten activity diagrams were redrawn, and the architecture, database and navigation diagrams '
      'were updated, following SRS Version 2.0 and SDD Version 2.0.'],
     'Past tense; what changed in the design.', True),

    ('12', 'Figure 4.1 Use Case Diagram — picture', 'Updated figure', '(PSM 1 use case diagram, 20 use cases)',
     ['The use case diagram of SRS Version 2.0 (28 use cases; Register and Login shown separately).'],
     'docs/srs/diagrams/png/use_case_diagram.png. Caption stays the same.', False),

    ('13', '4.3.1 Use Case Diagram and Description — paragraph after Figure 4.1', 'Numbers + added sentence',
     'Twenty use cases were illustrated on the use case diagram. [...] All twenty identified use cases are specified in detail in the following tables.',
     ['Twenty-eight use cases were illustrated on the use case diagram. [...] All twenty-eight identified use cases are specified in detail in the following tables.',
      'NEW, after the sentence about the administrators: In PSM 2, eight use cases were added: caregivers can update the progress of a '
      'service (UC021), elderly users and family members can rate a caregiver after a completed service (UC022), medicines can be '
      'managed in the application (UC023), elderly users respond to family link requests (UC024) and record their daily mood (UC025), '
      'family members can view the wellbeing insight (UC026), health readings can be recorded (UC027), and users can reset a forgotten '
      'password (UC028).'],
     'The eight new use cases of SRS Version 2.0.', True),

    ('14', 'Tables 4.1 to 4.20 (use case descriptions) — rows updated from SRS Version 2.0', 'Updated tables',
     'PSM 1 rows.',
     ['Rewritten rows (Actor(s), Pre-condition, Normal Flow, AF, EF, Post-condition) as in SRS Version 2.0: ' + ', '.join(
         f'{u} {UC[u]["name"]} ({UC[u]["cr"]})' for u in REWRITTEN) + '.',
      'Only new AF/EF lines added at the end of the rows (all other lines unchanged): ' + ', '.join(f'{u} {UC[u]["name"]}' for u in EXTRA_LINES) + '.',
      'Unchanged: UC012 View Request Status, UC016 View Assigned Requests.',
      'The "Description" row keeps the FYP1 text, except three that no longer match the system:'] +
     [f'{u}: "...{a}" → "...{b}"' for u, (a, b) in DESC_FIX.items()],
     'The text is the same as in SRS Version 2.0 (already final), so it does not need humanizing.', False),

    ('15', '4.3.1 — NEW Tables 4.21 to 4.28 after Table 4.20 (eight new use cases), each with the usual sentence before it', 'New tables', None,
     [f'Table 4.{20 + i} presents the use case description for the {UC[u]["name"]} use case ({u}).  Description: {NEW_UC_DESC[u]}'
      for i, u in enumerate(sorted(NEW_UC_DESC), 1)] +
     ['All other rows of these tables are taken from SRS Version 2.0, Section 3.2.'],
     'UC021 to UC028. You may humanize the eight Descriptions if you wish; the rest is from SRS Version 2.0.', False),

    ('16', '4.3.2 Sequence Diagrams — pictures and NEW figures', 'Updated and new figures', None,
     ['Pictures replaced by the redrawn diagrams of SRS Version 2.0: ' + ', '.join(f'{u} {UC[u]["name"]}' for u in SD_REDRAWN) + '.',
      'Figure 4.2 (SD001 Register / Login) becomes two figures: "SD001 — Register / Login (Register)" and a NEW figure "SD001 — Register / Login (Login)", because Version 2.0 draws them separately.',
      'NEW figures after SD019, each with the usual sentence before it: ' + ', '.join(
          f'SD{19 + i:03d} {UC[u]["name"]}' for i, u in enumerate(sorted(NEW_UC_DESC), 1)) + '.'],
     'docs/srs/diagrams/png/ucNNN_sd.png. The sentence before each figure follows the FYP1 pattern.', False),

    ('17', '4.3.3 Activity Diagrams — pictures and NEW figures', 'Updated and new figures', None,
     ['Pictures replaced by the redrawn diagrams of SRS Version 2.0: ' + ', '.join(f'{u} {UC[u]["name"]}' for u in AD_REDRAWN) + '.',
      'NEW figures after AD020, each with the usual sentence before it: ' + ', '.join(
          f'AD{20 + i:03d} {UC[u]["name"]}' for i, u in enumerate(sorted(NEW_UC_DESC), 1)) + '.'],
     'docs/srs/diagrams/png/ucNNN_ad.png.', False),

    ('18', '4.3.4 System Architecture Design — paragraph under the figure', 'Tense + added sentences',
     'The presentation layer was built with an Android mobile application using Kotlin in Android Studio. [...] it will manage all of '
     'the application\'s rules ...',
     ['The presentation layer was built with an Android mobile application using Kotlin and Jetpack Compose in Android Studio. [...] it '
      'manages all of the application\'s rules ...',
      'NEW at the end: In PSM 2 the architecture was refined. The Android application follows the MVVM pattern with a repository for '
      'each feature, and the server is organised into routes, services and repositories. The server also runs the rule-based wellbeing '
      'model and scheduled jobs, such as the checks for missed medicines and for the "no news" alert. Socket.IO delivers chat messages '
      'and notifications instantly while the application is open, the Brevo email service sends the password reset codes, and the '
      'server and the database were deployed on the Railway cloud platform.',
      'Figure 4.41 picture replaced by the architecture diagram of SDD Version 2.0.'],
     'SDD Version 2.0, Section 2.1 (CR-16, CR-18, CR-39, CR-43).', True),

    ('19', '4.4.1 Entity Relationship Diagram — NEW paragraph after the first paragraph, and the ERD picture', 'New paragraph + updated figure', None,
     ['During PSM 2 the database grew from seven entities to sixteen tables. The medication reminder was divided into three tables '
      '(medicine, daily times and dose log), family links became a separate table that records the elderly user\'s approval, and new '
      'tables were added for caregiver ratings, device tokens, password reset codes, mood answers, health readings and wellbeing '
      'alerts. The single User table with a user type was kept. The updated entity relationship diagram is shown below.',
      'Figure 4.42 picture replaced by the ERD of SDD Version 2.0 (sixteen tables).'],
     'SDD Version 2.0, Section 4.1 (CR-01 to CR-41).', True),

    ('20', '4.4.2 Data Dictionary — first paragraph: table numbers, and NEW sentences at the end', 'Error fix + added sentences',
     'Tables 4.11 through 4.17 present the data dictionary for the Smart Elder Care Mobile Application.',
     ['Tables 4.29 through 4.35 present the data dictionary for the Smart Elder Care Mobile Application.',
      'NEW at the end: These seven tables show the database design of PSM 1. Table 4.36 lists the sixteen tables of the implemented '
      'database, and the complete data dictionary of every table is given in Section 4.2 of SDD Version 2.0.'],
     'FYP1 error: the data dictionary tables were 4.21 to 4.27, not 4.11 to 4.17; after the eight new use case tables they are 4.29 to 4.35.', True),

    ('21', '4.4.2 Data Dictionary — the sentences before Tables 4.21 to 4.27', 'Error fix (capital letters) + numbers',
     'Table 4.21 presents the user Table. / the service Request Table / the sOS Alert Table / the medication Reminder Table / the '
     'notification Table / the chat Message Table / the caregiver Recommendation Table',
     ['Table 4.29 presents the User Table. / the Service Request Table / the SOS Alert Table / the Medication Reminder Table / the '
      'Notification Table / the Chat Message Table / the Caregiver Recommendation Table'],
     'FYP1 had wrong capital letters; numbers move by eight.', False),

    ('22', '4.4.2 Data Dictionary — NEW Table 4.36 after Table 4.35', 'New table', None,
     ['Sentence before it: Table 4.36 lists the tables of the implemented database.',
      'Table 4.36 Tables of the Implemented Database — two columns (Table, Description), sixteen rows, the same as Table 4.1 of SDD Version 2.0.'],
     'Taken from SDD Version 2.0.', False),

    ('23', '4.5 Interface Design — paragraph 1: tense, and NEW sentences at the end', 'Tense + added sentences',
     'The images illustrated here represent how the visual layout and organization of key application screens will be laid out.',
     ['The images illustrated here represent how the visual layout and organization of key application screens were laid out.',
      'NEW at the end: These screens are the prototypes produced in PSM 1. During PSM 2 the interface was redesigned to be clearer for '
      'elderly users, with a green and white colour scheme, line icons, pictures for every choice, read-aloud buttons and an SOS button '
      'that is held for three seconds. The screens of the implemented application are presented in Chapter 5.'],
     'The FYP1 prototypes stay (never remove); the real screens go to the new Chapter 5 (CR-21 to CR-37).', True),

    ('24', '4.6 Page Navigation Design — sentences before Figures 4.57 to 4.59, and the four pictures', 'Updated sentences + figures',
     '... medication reminder screen, chat screen, and profile management screen. / ... availability setting screen, and chat screen. / '
     '... notification screen, and chat screen.',
     ['... medication reminder screen, chat screen, profile management screen, and the My Health and My Family screens and the mood check-in card added in PSM 2.',
      '... availability setting screen, chat screen, and the New Requests and My Schedule screens added in PSM 2.',
      '... notification screen, chat screen, and the wellbeing, health readings and link relative screens added in PSM 2.',
      'Figures 4.57 to 4.60: pictures replaced by the navigation diagrams of SDD Version 2.0 (Figures 5.1 to 5.4 there).'],
     'New screens of PSM 2. Figure numbers in these sentences move with the new figures.', False),

    ('25', '4.7 Chapter Summary', 'Error fix + updated',
     'The project design included the use case diagram with twenty use cases, ten sequence diagrams, eleven activity diagrams, and the '
     'system architecture design. The database design included the entity relationship diagram and data dictionary covering seven '
     'entities. [...] The following chapter presents the conclusion of this project.',
     ['The project design included the use case diagram with twenty-eight use cases, their use case descriptions, sequence diagrams and '
      'activity diagrams, and the system architecture design. The database design included the entity relationship diagram and data '
      'dictionary covering seven entities, which grew to sixteen tables in the implemented database. [...] The following chapter '
      'presents the implementation and testing of the application.'],
     'FYP1 error: there were nineteen sequence and twenty activity diagrams, not ten and eleven. Chapter 5 is now Implementation and Testing.', False),
]

if __name__ == '__main__':
    build(sys.argv[1], 'Chapter 4', CHANGES)
    print('saved', sys.argv[1])
