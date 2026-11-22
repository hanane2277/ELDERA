# Builds SRS Version 2.0 (FYP2 template, IEEE Std 830-1998) from the PSM 1 SRS (Version 1.0).
# Text, tables and pictures that did not change are taken word for word from the PSM 1 document (fyp1.py);
# what changed during PSM 2 follows CHANGES.md (CR-01 to CR-46).
#   python build_srs.py <output.docx>
import os, sys
from fyp1 import para as P1, table as T1, media
from srs_doc import SrsDoc
from srs_usecases import USE_CASES as UC, MODULES, pictures

HERE = os.path.dirname(os.path.abspath(__file__))
DIA = os.path.join(HERE, 'diagrams')
NAME = 'Smart Elder Care Mobile Application'
AUTHOR = 'Hanane Mohsen Molla Mirzaie'

d = SrsDoc()


def pic(src):
    # 'png/...' = diagram redrawn for Version 2.0; anything else = picture kept from the PSM 1 document.
    return os.path.join(DIA, src) if src.startswith('png/') else media(src)


# ===================================================================== cover (as PSM 1, Version 2.0)
d.image(media('image79.png'), max_w=8.5, max_h=3)
d.p('SECJ 4134: Software Engineering Project II (FYP2)', bold=True, align='center', size=12, after=0)
d.p('2026/2027', align='center', after=40)
d.p('Software Requirements Specification', bold=True, align='center', size=18, after=0)
d.p('(SRS)', bold=True, align='center', size=18, after=60)
d.p(f'<< {NAME} (ELDERA) >>', align='center', size=13, after=50)
d.p('<<Version 2.0>>', align='center', size=12, after=80)
d.p(f'Prepared by: << {AUTHOR} >>', align='center', size=13)

# ===================================================================== revision page
d.new_section()
d.title('Revision Page')
d.label('a.   Overview')
d.p('This document is the Software Requirements Specification (SRS) Version 2.0 for the Smart Elder Care Mobile '
    'Application (ELDERA). Version 1.0 was written in PSM 1 before development started. Version 2.0 follows the FYP2 SRS '
    'template and updates the requirements to the system that was built, tested and released during PSM 2: the twenty '
    'use cases of Version 1.0 refined during the four development Sprints, eight new use cases (UC021 to UC028), the updated '
    'use case diagram, domain model and state machine diagrams, the redrawn sequence and activity diagrams, the external '
    'interfaces and the non-functional requirements. Requirements that did not change are kept exactly as in Version 1.0. '
    'Every change is listed in Appendix B.')
d.label('b.   Target Audience')
d.p(P1(1094))
d.bullets([P1(n) for n in range(1095, 1099)])
d.label('c.   Project Team Members')
d.table([['Team Member', 'Role', 'Assigned Modules'],
         [AUTHOR, 'Developer (individual project)', 'All modules (Section 3.2)'],
         ['Mr. Sasan Sarbast', 'Project Supervisor', 'Review and guidance']], [5, 5, 6])
d.label('d.   Version Control History')
v1 = T1(1102)[1]
d.table([['Version', 'Primary Author(s)', 'Description of Version', 'Date Completed'],
         [x[0] if len(x) == 1 else ' '.join(x) for x in v1],
         ['2.0', AUTHOR, 'PSM 2 update in the FYP2 template: refined use cases UC001-UC020, new use cases UC021-UC028, '
                         'updated diagrams, external interfaces and non-functional requirements (Appendix B)', '22/11/2026']],
        [1.8, 3.6, 8.0, 2.6])

d.page_break()
d.title('Table of Contents')
d.toc()

# ===================================================================== 1. Introduction
d.new_section()
d.footer_page_numbers(2)
d.h1('Introduction', newpage=False)
d.p(P1(1123))
d.h(2, '1.1 Purpose')
d.p(P1(1126))
d.p(P1(1127))
d.bullets([P1(n) for n in range(1128, 1132)])

d.h(2, '1.2 Scope')
d.p(P1(1133) + ' The application is named ELDERA.')
d.p('The application will provide the following core functionalities: user registration and authentication (with password '
    'reset), service request management, companionship requests, emergency SOS alerts (with a text message when there is no '
    'internet), medication management and reminders, family monitoring, a daily mood check-in, blood pressure and blood sugar '
    'records, real-time notifications, basic chat and communication, caregiver rating, a rule-based AI caregiver recommendation '
    'system and a rule-based AI wellbeing insight that alerts the family. The system supports four user roles: elderly users, '
    'caregivers, family members, and administrators, with access controlled through a Role-Based Access Control (RBAC) mechanism.')
d.p(P1(1135) + ' The wellbeing insight adds early warning: it combines signals the application already collects and tells the '
    'family when something seems wrong, even if the elderly user cannot press SOS.')
d.p('The system will not include real-time medical monitoring devices, integration with external healthcare or hospital systems, '
    'or advanced machine learning capabilities. The AI functionality is limited to two rule-based approaches implemented within '
    'the backend logic: the caregiver recommendation and the wellbeing risk score, both with fixed, explainable weights. Health '
    'readings are classified with simple home-monitoring limits and are not a medical diagnosis. The application will be developed '
    'for the Android platform only and requires an active internet connection to operate, except for medication reminders, which '
    'ring without internet, and the SOS text message, which uses the mobile network.')

d.h(2, '1.3 Definitions, Acronyms and Abbreviations')
d.p(P1(1139))
d.table_caption('Definitions, Acronyms and Abbreviations')
defs = [[r[0][0], r[1][0]] for r in T1(1140)]
defs += [['APK', 'Android Package, the installation file of an Android application'],
         ['BP', 'Blood pressure, recorded as the top (systolic) and bottom (diastolic) number in mmHg'],
         ['CR', 'Change Request, a design change recorded during PSM 2 implementation'],
         ['ELDERA', 'The name of the Smart Elder Care Mobile Application'],
         ['FCM', 'Firebase Cloud Messaging, Google\'s service for push notifications'],
         ['GPS', 'Global Positioning System, used to find the location of the phone'],
         ['Haversine', 'Formula that gives the distance in kilometres between two GPS positions'],
         ['MoSCoW', 'Prioritisation technique: Must have, Should have, Could have, Won\'t have'],
         ['SMS', 'Short Message Service (text message) of the mobile network'],
         ['Socket.IO', 'Library for real-time, two-way communication between the app and the server'],
         ['Top-5', 'The five best-ranked caregivers returned by the recommendation'],
         ['TTS', 'Text-to-speech: the phone reads a text aloud'],
         ['Wellbeing score', 'Risk score from 0 to 100 calculated from mood, medicines, SOS, app use and health readings']]
d.table(defs, [3.5, 12.5])

d.h(2, '1.4 References')
d.p(P1(1143))
d.table_caption('References')
refs = [[r[0][0], r[1][0]] for r in T1(1144)]
n = len(refs)
refs += [[str(n), f'{AUTHOR} (2026). Software Requirements Specification Version 1.0: Smart Elder Care Mobile Application. Universiti Teknologi Malaysia'],
         [str(n + 1), 'Google (2026). Firebase Cloud Messaging documentation. https://firebase.google.com/docs/cloud-messaging'],
         [str(n + 2), 'Google (2026). Android Developers: Jetpack Compose, AlarmManager and SmsManager. https://developer.android.com'],
         [str(n + 3), 'Socket.IO (2026). Socket.IO documentation. https://socket.io/docs/'],
         [str(n + 4), 'World Wide Web Consortium (2018). Web Content Accessibility Guidelines (WCAG) 2.1. W3C Recommendation'],
         [str(n + 5), 'Satzinger, J., Jackson, R. and Burd, S. (2011). Systems Analysis and Design in a Changing World (6th ed.). Cengage Learning']]
d.table(refs, [1.2, 14.8])

d.h(2, '1.5 Overview')
d.p('This SRS document is organised into three main sections and two appendices. Section 1 provides an introduction to the '
    'document, including its purpose, scope, definitions, references, and overview. Section 2 gives the overall description of '
    'the Smart Elder Care Mobile Application: the use case diagram, the product perspective and its interfaces, the product '
    'functions, the user characteristics, the constraints, the assumptions and dependencies, and the apportioning of requirements '
    'to Sprints and future versions. Section 3 presents the specific requirements: the domain model and state machine diagrams, '
    'the external interface requirements, the system features organised by module, with a use case description, a sequence '
    'diagram and an activity diagram for every use case, and the performance requirements, design constraints, software system '
    'attributes and other requirements. Appendix A contains the evidence of requirements elicitation artefacts, and Appendix B '
    'lists the changes from Version 1.0.')

# ===================================================================== 2. Overall Description
d.h1('Overall Description')
d.p('This section describes the general factors that affect the Smart Elder Care Mobile Application and its requirements. '
    'It does not state specific requirements; these are defined in detail in Section 3. The functions of the system are shown '
    'in the use case diagram in Figure 2.1. Compared with Version 1.0, the diagram shows Register and Login as separate use '
    'cases (UC001 and UC002) and adds eight use cases found to be necessary during development (UC021 to UC028).')
d.figure(os.path.join(DIA, 'png/use_case_diagram.png'), f'Use Case Diagram of {NAME}', max_h=22)

d.h(2, '2.1 Product Perspective')
d.p(P1(1221).replace('intelligently matches', 'matches'))
d.p('The product is a new, self-contained system; it is not a component of a larger system. It is made of three parts: '
    'the ELDERA Android application used by all four roles, a backend server (Node.js and Express) that holds the business rules, '
    'the recommendation and wellbeing algorithms and the scheduled checks, and a MySQL database. The backend and the database run '
    'on a cloud platform (Railway). The system uses four external services: Firebase Cloud Messaging for push notifications, an '
    'email service (Brevo) for password reset codes, the mobile network for the offline SOS text message, and the phone\'s own '
    'services (GPS location, alarms, text-to-speech and speech recognition). Figure 2.2 shows the system and its external interfaces.')
d.figure(os.path.join(DIA, 'png/context_diagram.png'), f'System Context Diagram of {NAME}', max_h=12)

d.h(3, '2.1.1 System Interfaces')
d.p('Table 2.1 lists the users and external systems that interface with the system and the functions (use cases) each one uses, '
    'based on the use case diagram in Figure 2.1.')
d.table_caption('System Interfaces')
d.table([['User / External System', 'Functions (Use Cases)'],
         ['Elderly User', 'UC001 Register, UC002 Login, UC003 Trigger SOS, UC004 Receive Medication Reminder, UC005 Request Service, '
                          'UC006 Request Companionship, UC007 Recommend Caregiver, UC011 Send Message, UC012 View Request Status, '
                          'UC013 Cancel Request, UC014 Manage Profile, UC017 Receive Notifications, UC022 Rate Caregiver, '
                          'UC023 Manage Medication, UC024 Respond to Link Request, UC025 Record Daily Mood, UC027 Record Health Reading, UC028 Reset Password'],
         ['Caregiver', 'UC001, UC002, UC009 Respond to Requests, UC011, UC014, UC015 Set Availability, UC016 View Assigned Requests, UC017, '
                       'UC021 Update Service Progress, UC023, UC027, UC028; receives SOS alerts (UC003)'],
         ['Family Member', 'UC001, UC002, UC008 View Elderly Updates, UC011, UC014, UC017, UC018 Link to Elderly User, UC022, UC023, '
                           'UC026 View Wellbeing Insight, UC027, UC028; receives SOS, missed medicine, mood, wellbeing and no news alerts'],
         ['Administrator', 'UC002, UC010 Manage Users, UC014, UC017, UC019 Approve Caregivers, UC020 Monitor Requests'],
         ['Firebase Cloud Messaging', 'Delivers push notifications to the phone, also when the application is closed (UC017)'],
         ['Email service (Brevo)', 'Sends the 6-digit password reset code (UC028)'],
         ['Mobile network (SMS)', 'Carries the SOS text message to the emergency contact when there is no internet (UC003 EF1)'],
         ['Phone services', 'GPS location (UC003, UC005, UC006, UC015), alarms (UC004), text-to-speech and speech recognition (elderly screens)']],
        [4.2, 11.8])

d.h(3, '2.1.2 User Interfaces')
d.p('The users interact with the system only through the ELDERA Android application. The interface is designed for elderly '
    'users with little technical experience, poor eyesight or who cannot read, as found in the stakeholder survey (Appendix A):')
d.bullets(['Each role has its own dashboard. The elderly user\'s dashboard shows the SOS card first, then the mood question and a list of large rows (Request Service, Companionship, Medication, My Health, Chat, My Requests, My Family, My Profile), each with a line icon and one line of live information.',
           'Text is at least 16 sp and buttons are at least 56 dp high; colours meet the WCAG 2.1 AA contrast ratio. Red is used only for SOS and danger.',
           'Every choice in the request and medicine forms is a picture tile, so an elderly user who cannot read can still use it.',
           'Elderly screens have speaker buttons that read the row, question or message aloud, and microphone buttons for voice typing.',
           'Actions that cannot be undone ask for confirmation; the SOS alert is sent only after the button is held for 3 seconds.',
           'Error messages are written in plain words under the field that needs to be corrected.',
           'The application is in English and is always laid out left to right, whatever the phone language.'])

d.h(3, '2.1.3 Hardware Interfaces')
d.p('The application runs on an Android phone with a touch screen. It uses the phone\'s GPS (location of requests, caregivers and '
    'SOS alerts), the mobile network (internet and SMS), the speaker and microphone (read-aloud and voice typing) and the vibration '
    'motor and alarm (reminders). The server side needs no special hardware: it runs on a cloud host reached over the internet.')

d.h(3, '2.1.4 Software Interfaces')
d.p('The system uses the software products in Table 2.2. Their use is detailed in Section 3.1.3.')
d.table_caption('Software Interfaces')
d.table([['Name', 'Mnemonic', 'Version', 'Source', 'Purpose'],
         ['Android operating system', 'Android', '8.0 (API 26) to 17 (API 37)', 'Google', 'Runs the mobile application'],
         ['Node.js runtime', 'Node.js', '24 LTS', 'OpenJS Foundation', 'Runs the backend server'],
         ['Express web framework', 'Express', '5', 'OpenJS Foundation', 'REST API of the backend'],
         ['MySQL database', 'MySQL', '8.4 LTS', 'Oracle', 'Stores all system data'],
         ['Socket.IO', 'Socket.IO', '4', 'socket.io', 'Real-time chat and notifications'],
         ['Firebase Cloud Messaging', 'FCM', 'HTTP v1 API', 'Google', 'Push notifications'],
         ['Brevo transactional email API', 'Brevo', 'v3', 'Brevo', 'Password reset emails'],
         ['Android TextToSpeech, SpeechRecognizer, AlarmManager, SmsManager', '-', 'Android 8.0+', 'Google', 'Read-aloud, voice typing, reminders, offline SOS'],
         ['Railway cloud platform', 'Railway', '-', 'Railway Corp.', 'Hosts the backend and database']],
        [4.2, 2.2, 3.0, 2.6, 4.0])

d.h(3, '2.1.5 Communication Interfaces')
d.p('The application and the server communicate over the internet with HTTPS (REST requests and JSON answers) and with a '
    'Socket.IO connection for real-time messages. Push notifications are delivered through Firebase Cloud Messaging. The offline '
    'SOS uses a standard SMS. The server sends emails through the Brevo HTTPS API. The details are given in Section 3.1.4.')

d.h(3, '2.1.6 Memory')
d.p('The installation file (APK) is about 12 MB and the application runs on phones with 2 GB of RAM or more. Data kept on the '
    'phone is small: the login token, the server address, the medicine schedule for the reminders and the dose results waiting to '
    'be sent. The server needs about 512 MB of memory; the size of the database grows with the number of users, requests, '
    'messages and readings.')

d.h(3, '2.1.7 Operations')
d.bullets(['**User-initiated operations:** all use cases are started by a user in the application, except the ones below.',
           '**Unattended operations (server):** every minute the server forwards offers not answered within 30 minutes (UC009 AF2); every 15 minutes it checks the wellbeing of every elderly user with family and sends the wellbeing and no news alerts (UC026).',
           '**Unattended operations (phone):** medication reminders ring at their times, repeat after 15 minutes and record a missed dose (UC004), also without internet and after the phone restarts.',
           '**Data processing support:** dose results recorded offline are sent when the phone is online again; sending them twice does not create duplicates.',
           '**Backup and recovery:** the database is stored on a persistent cloud volume; a full copy can be exported and loaded again with the database scripts. Accounts are deactivated, not deleted, so they can be re-activated.'])

d.h(3, '2.1.8 Site Adaptation Requirements')
d.bullets(['The server settings are environment variables: database connection, JWT secret, Firebase key, email key and sender, time zone (Asia/Baghdad), the no news hour (12:00) and the wellbeing check interval (15 minutes).',
           'The first administrator account is created by the database setup script; there is no public sign-up for administrators.',
           'The server address is built into the APK and can be changed on the phone from a hidden setting on the Login screen if the server moves.',
           'The recommendation radius (10 km), the offer timeout (30 minutes) and the health reading limits are fixed in the backend and can be changed in one place.'])

d.h(2, '2.2 Product Functions')
d.p('The major functions of the Smart Elder Care Mobile Application are summarised by module in Table 2.3, with reference to the '
    'use case diagram in Figure 2.1. The detailed requirements of each function are given in Section 3.2.')
d.table_caption(f'Description of Module and Functions for {NAME}')
mod_rows = [[r[0][0], r[1][0], r[2][0]] for r in T1(1226)]
i7 = next(i for i, r in enumerate(mod_rows) if 'UC007' in r[1])
mod_rows[i7][2] += ' (proximity, rating and experience within 10 km; availability is a filter)'
mod_rows += [['Service Request Module', 'UC022 — Rate Caregiver', 'Allows elderly users and family members to rate the caregiver with 1 to 5 stars after a completed service'],
             ['Caregiver Management Module', 'UC021 — Update Service Progress', 'Allows caregivers to start and complete an assigned service'],
             ['Medication Module', 'UC023 — Manage Medication', 'Allows elderly users, family members and caregivers to add, change and remove medicines with their daily reminder times'],
             ['Family Monitoring Module', 'UC024 — Respond to Link Request', 'Allows elderly users to accept or decline a family member\'s link request'],
             ['Wellbeing and Health Module', 'UC025 — Record Daily Mood', 'Allows elderly users to answer How do you feel today? once a day; the family is notified'],
             ['', 'UC026 — View Wellbeing Insight', 'Calculates an explainable wellbeing risk score, shows it to family members and alerts them, including the no news alert'],
             ['', 'UC027 — Record Health Reading', 'Allows recording blood pressure and blood sugar readings, shown with a chart; out-of-range readings alert the family'],
             ['User Authentication Module', 'UC028 — Reset Password', 'Allows users to set a new password with a 6-digit code sent by email']]
d.table(mod_rows, [4.2, 4.6, 7.2])

d.h(2, '2.3 User Characteristics')
d.p(P1(1150))
roles = [('Elderly User', 1154, 1157, range(1161, 1171), [
            'US022: As an elderly user, I want to rate the caregiver after a completed service so that good caregivers are recommended more often.',
            'US023: As an elderly user, I want to add my medicines with their times so that I am reminded at the right time.',
            'US024: As an elderly user, I want to accept or decline a family member\'s link request so that only people I trust can follow my care.',
            'US025: As an elderly user, I want to tell the app how I feel today so that my family knows I am well or can call me.',
            'US027: As an elderly user, I want to record my blood pressure and blood sugar so that changes are noticed early.',
            'US028: As a user, I want to reset my password myself so that I can log in again if I forget it.']),
         ('Caregiver', 1174, 1178, range(1182, 1188), [
            'US021: As a caregiver, I want to mark when I start and complete a service so that the elderly user and the family know the progress.',
            'US023: As a caregiver, I want to see and update the medicines of the person I care for so that the reminders stay correct.',
            'US027: As a caregiver, I want to record a health reading during a visit so that the family is informed.']),
         ('Family Member', 1192, 1197, range(1201, 1206), [
            'US022: As a family member, I want to rate the caregiver after a completed service so that I can share my experience when my relative cannot.',
            'US023: As a family member, I want to manage my elderly relative\'s medicines so that their reminders are set up correctly.',
            'US026: As a family member, I want to see a wellbeing score with its reasons and be alerted early so that I can act before an emergency.',
            'US027: As a family member, I want to record and see my relative\'s health readings so that I notice changes.']),
         ('Administrator', 1209, 1213, range(1215, 1218), [])]
for i, (role, desc, need, stories, new) in enumerate(roles, 1):
    d.h(3, f'2.3.{i} User Role {i}: < {role} >')
    d.p(P1(desc))
    d.label('User Need')
    d.p(P1(need))
    d.label('User Stories')
    d.bullets([P1(n) for n in stories] + new)

d.h(2, '2.4 Constraints')
d.bullets(['**Regulatory policies:** personal and health data must be protected according to the applicable data protection regulations (Section 3.6).',
           '**Hardware limitations:** Android phones only; GPS is needed to request a service and to share the SOS location; the offline SOS needs mobile network coverage for SMS.',
           '**Interfaces to other applications:** push notifications to a closed application depend on Firebase Cloud Messaging and Google Play services on the phone.',
           '**Criticality of the application:** SOS and medication reminders are safety related. The SOS has an SMS fallback and reminders work offline, but ELDERA does not replace the official emergency services; the elderly user can always call the emergency contact from the SOS screens.',
           '**Health information:** blood pressure and blood sugar limits are simple home-monitoring limits and the wellbeing score is an early warning, not a medical diagnosis.',
           '**Safety and security considerations:** all access is checked by role on the server; family members see an elderly user\'s data only after the elderly user approves the link.',
           '**Project constraints:** one developer, the PSM 2 schedule (1 October to 10 December 2026) and free or trial cloud services.'])

d.h(2, '2.5 Assumption and Dependencies')
d.bullets(['Users have an Android 8.0 or newer phone with internet access (mobile data or Wi-Fi) most of the time.',
           'The elderly user\'s emergency contact phone number is correct and can receive SMS.',
           'Caregivers keep location turned on while available, so their distance can be calculated.',
           'The phone allows exact alarms and notifications for ELDERA, so reminders and alerts are shown on time.',
           'Firebase Cloud Messaging, the Railway cloud platform and the Brevo email service remain available. If any of them changes, the related requirements (UC017, deployment, UC028) must be reviewed.',
           'Family members accept to be informed about their relative, and elderly users agree to share their information with the family members they approve.'])

d.h(2, '2.6 Apportioning of Requirements')
d.p(P1(1243).replace('will be maintained', 'was maintained').replace('which will be carried out', 'which were carried out')
    .replace('Table 2.2', 'Table 2.4'))
d.p('All user stories of Version 1.0 were completed during PSM 2. The user stories found during development (US021 to US028) were '
    'added to the Sprint in which they were needed. The status of every item is now Done.')
d.table_caption(f'Product Backlog for the {NAME}')
backlog = []
for r in T1(1247)[1:]:
    backlog.append([r[0][0], r[1][0], r[2][0], r[3][0], 'Done', r[5][0]])
extra = {'Sprint 1': [('US028', 'Reset Password', 'Should have')],
         'Sprint 2': [('US021', 'Update Service Progress', 'Must have'), ('US022', 'Rate Caregiver', 'Should have')],
         'Sprint 3': [('US023', 'Manage Medication', 'Must have')],
         'Sprint 4': [('US024', 'Respond to Link Request', 'Must have'), ('US025', 'Record Daily Mood', 'Should have'),
                      ('US026', 'View Wellbeing Insight', 'Should have'), ('US027', 'Record Health Reading', 'Could have')]}
rows, cur = [], None
for r in backlog:
    if r[0]:
        if cur:
            rows += [['', i, n, p, 'Done', AUTHOR] for i, n, p in extra[cur]]
        cur = r[0].split(' —')[0].split(' -')[0].strip()
    rows.append(r)
rows += [['', i, n, p, 'Done', AUTHOR] for i, n, p in extra[cur]]
d.table([['Sprint', 'ID', 'User Story', 'Priority', 'Status', 'Assignee']] + rows, [3.6, 1.5, 4.0, 2.2, 1.5, 3.2])
d.p('The following requirements are delayed until future versions of the system:')
d.bullets(['More languages (Kurdish, Arabic and others) for elderly users who do not speak English.',
           'Video calls between the elderly user, family members and caregivers.',
           'Online payment for care services.',
           'Automatic fall detection with the phone sensors or a wearable device.',
           'An iOS version of the application.'])

# ===================================================================== 3. Specific Requirements
d.h1('Specific Requirements')
d.p('This section contains all the software requirements of the Smart Elder Care Mobile Application to a level of detail sufficient '
    'to design the system and to test that the system satisfies them. Every requirement has a unique identifier (UC001 to UC028) and '
    'is described with its inputs, outputs and the functions performed by the system.')
d.p('The domain model of the system is illustrated in Figure 3.1 below, showing the main classes, their attributes and their '
    'relationships. Table 3.1 explains each class.')
d.figure(os.path.join(DIA, 'png/domain_model.png'), 'Domain Model', max_h=20)
d.table_caption('Description of the Classes of the Domain Model')
d.table([['Class', 'Description and relationships'],
         ['User', 'Every person with an account (name, username, email, phone number, address, location, active or not, last use of the app). Elderly User, Caregiver, Family Member and Admin are kinds of User.'],
         ['ElderlyUser', 'The person being cared for, with medical notes and an emergency contact. Submits requests, triggers SOS alerts, has medicines, mood answers and health readings.'],
         ['Caregiver', 'Gives services; has experience, specialization, availability, approval status and average rating. Responds to the requests offered to it.'],
         ['FamilyMember', 'Follows one or more elderly users through a FamilyLink.'],
         ['Admin', 'Manages users, approves caregivers and monitors requests.'],
         ['FamilyLink', 'Connects a family member and an elderly user, with the relationship and the status (pending, approved, rejected). Many-to-many.'],
         ['ServiceRequest', 'A service or companionship request: type, category or activity, time, duration, address, location and status (see Figure 3.2).'],
         ['CaregiverRecommendation', 'One of the Top-5 caregivers of a request with its score, rank, distance and offer status (waiting, offered, accepted, declined, expired).'],
         ['CaregiverRating', 'The 1 to 5 stars and comment given once for a completed request.'],
         ['SOSAlert', 'An emergency alert with time, location and status (active, resolved, cancelled; see Figure 3.3).'],
         ['Medication, MedicationSchedule, MedicationLog', 'A medicine with its dosage, its daily times and the taken or missed result of every dose.'],
         ['MoodCheckin', 'The elderly user\'s answer (good, okay, not well) for one day.'],
         ['HealthReading', 'A blood pressure or blood sugar reading with its status (low, normal, high).'],
         ['WellbeingAlert', 'A wellbeing or no news alert sent to the family for one day, with level, score and reasons.'],
         ['Notification, ChatMessage', 'Messages to a user from the system and messages between two users.'],
         ['DeviceToken, PasswordReset', 'The phone tokens for push notifications and the single-use password reset codes of a user.']],
        [4.5, 11.5])
d.p(P1(1235).replace('Figure 2.3', 'Figure 3.2').replace('state diagram', 'state machine diagram') +
    ' Compared with Version 1.0, a declined or expired offer goes to the next recommended caregiver, and cancelling is possible '
    'until the service starts.')
d.figure(os.path.join(DIA, 'png/state_service_request.png'), 'State Machine Diagram of ServiceRequest', max_h=18)
d.p('The SOSAlert class also has states, illustrated in Figure 3.3.')
d.figure(os.path.join(DIA, 'png/state_sos_alert.png'), 'State Machine Diagram of SOSAlert', max_h=10)

d.h(2, '3.1 External Interface Requirements')
d.h(3, '3.1.1 User Interfaces')
d.p('The main screens of the application are listed in Table 3.2. All screens follow the rules of Section 2.1.2.')
d.table_caption('Main Screens of the Application')
d.table([['Screen', 'Users', 'Main elements'],
         ['Splash, Login, Register, Forgot Password', 'All', 'Picture of ELDERA; login with email, phone or username; role choice with large cards; 6-digit code form'],
         ['Elderly dashboard', 'Elderly User', 'SOS card, How do you feel today? card, rows with live information and speaker buttons'],
         ['Request form, Recommended caregivers, My Requests, Request details', 'Elderly User', 'Picture tiles, date and time choices, Top-5 caregiver cards with Listen button, status card, cancel and rating'],
         ['Emergency SOS and Alert Status', 'Elderly User', 'Live location, who will be told, press-and-hold button, notified contacts, Cancel Alert, call button'],
         ['Medication, Medicine form, Reminder', 'Elderly User, Family Member, Caregiver', 'Today\'s doses, picture times, full-screen reminder with I took it and Remind me in 15 minutes'],
         ['My Health', 'Elderly User, Family Member, Caregiver', 'Latest readings with Low/Normal/High, add forms, 30-day chart'],
         ['Chat', 'Elderly User, Family Member, Caregiver', 'Contacts with unread counts, conversation, quick replies, voice typing'],
         ['My Family / Link relative', 'Elderly User / Family Member', 'Accept or decline link requests; link form with relationship'],
         ['Family dashboard and relative\'s page', 'Family Member', 'Wellbeing card, mood, medicines today, health readings, next visit, last 14 days'],
         ['Caregiver dashboard, New Requests, My Schedule', 'Caregiver', 'Availability switch, offers with Accept/Decline, Start/Complete Service'],
         ['Administrator Panel', 'Administrator', 'Users, Pending caregivers and Requests tabs with search and filters'],
         ['Profile, Edit Profile, Change Password, Notifications', 'All', 'Personal details, password form, notification list']],
        [4.6, 3.4, 8.0])

d.h(3, '3.1.2 Hardware Interfaces')
d.bullets(['**Location:** Android location service (GPS or network). The position is read when a request is created, when a caregiver turns availability on and when SOS is opened; without a position the home address is used for SOS.',
           '**Mobile network:** internet (4G/5G or Wi-Fi) for all online functions; SMS for the offline SOS (needs the SEND_SMS permission).',
           '**Audio:** speaker for read-aloud and the reminder sound; microphone through the phone\'s speech recogniser for voice typing.',
           '**Alarm and vibration:** exact alarms for reminders that ring over the lock screen and after a restart.'])

d.h(3, '3.1.3 Software Interfaces')
d.p('The Android application uses the backend through the REST API groups in Table 3.3. All requests except registration, login, '
    'password reset and the health check need a valid JWT token, and the server checks the role of the user for every request.')
d.table_caption('Backend API Groups')
d.table([['API group', 'Main operations', 'Use cases'],
         ['/api/auth', 'register, login, forgot-password, reset-password, me', 'UC001, UC002, UC028'],
         ['/api/users', 'profile, change password, notifications, device tokens', 'UC014, UC017'],
         ['/api/requests, /api/caregivers', 'create, list, recommendations, select, cancel, accept, decline, start, complete, rating, availability', 'UC005-UC007, UC009, UC012, UC013, UC015, UC016, UC021, UC022'],
         ['/api/sos', 'preview, send, active, details, cancel, resolve', 'UC003'],
         ['/api/medications', 'list, add, change, remove, dose results, history', 'UC004, UC023'],
         ['/api/vitals', 'list, add and remove health readings', 'UC027'],
         ['/api/moods', 'today\'s answer, save answer', 'UC025'],
         ['/api/chat', 'contacts, messages, read', 'UC011'],
         ['/api/links, /api/family', 'link requests and answers, relative overview with wellbeing', 'UC008, UC018, UC024, UC026'],
         ['/api/admin', 'users, activate, deactivate, pending caregivers, approval, requests', 'UC010, UC019, UC020']],
        [4.2, 7.6, 4.2])
d.p('Push notifications are sent with the Firebase Cloud Messaging HTTP v1 API as data messages, so the application builds the '
    'notification itself and opens the right screen. Password reset emails are sent with the Brevo transactional email API. '
    'On the phone, the application uses the Android TextToSpeech, SpeechRecognizer, AlarmManager and SmsManager interfaces.')

d.h(3, '3.1.4 Communication Interfaces')
d.bullets(['**HTTPS:** every request between the application and the server is encrypted with TLS. Messages are JSON; errors have the form { error: { code, message, details } }.',
           '**Authentication:** a JSON Web Token (HS256, valid for 7 days) is sent in the Authorization header; login is limited to 10 attempts per network address per 15 minutes.',
           '**Socket.IO (WebSocket over TLS):** keeps a live connection while the application is open, for chat messages and instant notifications.',
           '**Firebase Cloud Messaging:** delivers notifications when the application is in the background or closed.',
           '**SMS:** standard text message, at most two parts, used only for the offline SOS.',
           '**Database connection:** the server reaches MySQL over the cloud platform\'s private network; the database has no public address.'])

d.h(2, '3.2 System Features')
d.p(P1(1253).replace('user story', 'use case').replace('User Story', 'Use Case').replace('user stories', 'use cases')
    .replace('Product Backlog', 'Product Backlog (Table 2.4)').replace('(Figure 2.1)', '(Figure 2.1)')
    + ' The system features are organised by module. Use cases that did not change keep the description and the diagrams of '
      'Version 1.0; the others were updated, and the reason for each change is given in Appendix B.')
for mi, (mod, purpose, ucs) in enumerate(MODULES, 1):
    d.h(3, f'3.2.{mi} Module <{mod}>')
    names = ', '.join(f"{u} {UC[u]['name']}" for u in ucs)
    d.p(f'This module covers {purpose}. It contains the following use cases from Figure 2.1: {names}.')
    for ui, u in enumerate(ucs, 1):
        uc = UC[u]
        d.h(4, f"3.2.{mi}.{ui} {u}: Use Case <{uc['name']}>")
        d.table_caption(f"Use Case Description for <{uc['name']}>")
        d.uc_table(uc)
        sd, ad = pictures(u)
        d.figure(pic(sd), f"Sequence Diagram for <{uc['name']}>", max_h=20)
        d.figure(pic(ad), f"Activity Diagram for <{uc['name']}>", max_h=20)

d.h(2, '3.3 Performance Requirements')
d.p(P1(1608) + ' This applies to every use case, in particular login (UC002), requests and recommendation (UC005 to UC007) and the family dashboard (UC008).')
d.p('**SOS delivery:** an SOS alert must reach the connected helpers within 5 seconds of being sent (UC003), and the press-and-hold time is exactly 3 seconds.')
d.p('**Reminders:** medication reminders must ring at the scheduled minute, also without internet (UC004).')
d.p('**Recommendation:** the Top-5 caregivers must be returned in the same response as the saved request (UC007).')
d.p(P1(1610))
d.p(P1(1612))

d.h(2, '3.4 Design Constraints')
d.p(P1(1622))
d.bullets(['Hardware Constraints: The Smart Elder Care Mobile Application requires a minimum of Android version 8.0 and an internet connection to operate, except for medication reminders and the offline SOS text message. The development environment requires a minimum of an Intel Core i5 processor, 8 GB of RAM, and 256 GB of storage. An Android device or the Android Emulator is required for testing purposes.',
           'Software Constraints: The application must be developed using Kotlin with Jetpack Compose for the Android frontend, Node.js and Express.js for the backend, and MySQL for database management. The system must use RESTful APIs over HTTPS for all client-server communications, with Socket.IO for real-time messages.',
           P1(1625).replace('password hashing', 'password hashing (bcrypt)'),
           'Compatibility Constraints: The application must be compatible with Android version 8.0 (API 26) and above, and is tested up to Android 17 (API 37). The backend server must be compatible with Node.js version 24 LTS, because version 14 is no longer supported.',
           P1(1627)])

d.h(2, '3.5 Software System Attributes')
d.p(P1(1591).replace('performance requirements, and other requirements', 'performance requirements, and other requirements in Sections 3.3 to 3.6'))
d.bullets([P1(1596) + ' Every action is shown with a picture or line icon, and the elderly user\'s screens can be read aloud.',
           P1(1598),
           P1(1600),
           P1(1602),
           P1(1604)])

d.h(2, '3.6 Other Requirements')
d.bullets([P1(1616) + ' A family member can see an elderly user\'s information only after the elderly user approves the link.',
           P1(1618),
           'Accessibility: Text and background colours must meet the WCAG 2.1 AA contrast ratio, and every function used by the elderly user must be usable without reading, through pictures and read-aloud.'])

# ===================================================================== appendices
d.h1('Appendix A: <Evidence of Requirements Elicitation Artefacts>', number=False)
d.p(P1(1631))
for i in range(83, 92):
    d.image(media(f'image{i}.png'), max_w=15, max_h=20)

d.h1('Appendix B: Changes from Version 1.0', number=False)
d.p('The table lists every change from SRS Version 1.0. The change requests (CR) were recorded during PSM 2 implementation and '
    'are explained in Chapter 4 of the thesis.')
changes = [['Item', 'Version 1.0', 'Version 2.0', 'CR']]
changes += [['Template', 'User story layout of PSM 1', 'FYP2 SRS template (IEEE Std 830-1998), organised by modules', '-'],
            ['Use case diagram', 'Register/Login as one use case; 19 use cases shown', 'UC001 and UC002 separate; UC021-UC028 added', '-'],
            ['Request lifecycle', 'Database and state diagram used different states', 'Pending, Recommended, Assigned, In Progress, Completed, Cancelled', 'CR-01'],
            ['Caregiver declines (UC009)', 'Back to Pending and a new recommendation', 'Automatic offer to the next caregiver; 30-minute timeout', 'CR-02'],
            ['Cancel request (UC013)', 'Not possible once assigned', 'Possible until the service starts', 'CR-03'],
            ['Recommendation (UC007)', 'Availability 30 %, proximity 30 %, rating 25 %, experience 15 %', 'Availability as a filter; 10 km radius; weights 42.86 / 35.71 / 21.43 %; Top-5', 'CR-04'],
            ['Domain model', 'Separate ServiceRequest and CompanionshipRequest; MedicationReminder; FamilyMember monitors 1..* elderly users',
             'One ServiceRequest with a request type; Medication with schedule and log; FamilyLink (many-to-many); new classes for rating, mood, health readings and wellbeing alerts', 'CR-01, CR-07, CR-08'],
            ['Location', 'Text field', 'GPS latitude and longitude plus address', 'CR-05'],
            ['SOS (UC003)', 'Confirmation prompt; internet required', 'Press and hold 3 seconds; cancel and handled; SMS when offline', 'CR-06, CR-36, CR-40'],
            ['Medication (UC004, UC023)', 'Only receiving reminders', 'Manage medicines; reminders on the phone; missed dose alerts', 'CR-07'],
            ['Family link (UC018, UC024)', 'Immediate link with an email', 'Request approved by the elderly user', 'CR-08'],
            ['Login (UC002, UC028)', 'Email and password', 'Email, phone or username; password reset by email code', 'CR-25, CR-26'],
            ['Service progress and rating', 'No use case', 'UC021 and UC022 (family members may also rate)', 'CR-28, CR-38'],
            ['Mood, wellbeing and health', 'Not included', 'UC025, UC026 (AI wellbeing insight, no news alert), UC027', 'CR-35, CR-39, CR-41'],
            ['Interface and accessibility', 'Large text and clear icons', 'Picture tiles, read-aloud, voice typing, green theme, always left to right', 'CR-22 to CR-24, CR-33 to CR-37, CR-44'],
            ['Technology', 'Node.js 14 or later; MySQL 8.0', 'Node.js 24 LTS, Express 5, MySQL 8.4, Socket.IO, cloud deployment', 'CR-43, CR-46']]
d.table(changes, [3.4, 4.4, 6.0, 2.2])

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'SRS_v2.0.docx')
d.save(out)
print('saved', out)
print('diagrams still missing:', len(d.missing))
for m in d.missing: print('  ', os.path.relpath(m, HERE))
