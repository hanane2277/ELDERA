# Builds SDD Version 2.0 (FYP2 SDD template) from the PSM 1 SDS (Version 1.0) in the FYP1 document.
# Unchanged text and tables are read word for word from the PSM 1 document (fyp1.py); changes follow CHANGES.md.
#   python build_sdd.py <output.docx>
import os, sys
from fyp1 import para as P1, table as T1, media
from srs_doc import SrsDoc
from srs_usecases import USE_CASES as UC, pictures
from sdd_model import MODULES
import schema

HERE = os.path.dirname(os.path.abspath(__file__))
DIA = os.path.join(HERE, 'diagrams', 'png')
SHOTS = os.path.join(HERE, '..', 'screenshots')
NAME = 'Smart Elder Care Mobile Application'
AUTHOR = 'Hanane Mohsen Molla Mirzaie'
d = SrsDoc()
fix = lambda s: s.replace('�', '—')


def dia(name):
    return os.path.join(DIA, name + '.png')


def pic(src):
    return os.path.join(HERE, 'diagrams', src) if src.startswith('png/') else media(src)


# ===================================================================== cover
d.image(media('image79.png'), max_w=8.5, max_h=3)
d.p('SECJ 4134: Software Engineering Project II (FYP2)', bold=True, align='center', size=12, after=0)
d.p('2026/2027', align='center', after=40)
d.p('Software Design Specification', bold=True, align='center', size=18, after=0)
d.p('(SDS)', bold=True, align='center', size=18, after=60)
d.p(f'<< {NAME} (ELDERA) >>', align='center', size=13, after=50)
d.p('<<Version 2.0>>', align='center', size=12, after=80)
d.p(f'Prepared by: << {AUTHOR} >>', align='center', size=13)

# ===================================================================== revision page
d.new_section()
d.title('Revision Page')
d.label('a.   Overview')
d.p('This document is the Software Design Specification (SDS) Version 2.0 for the Smart Elder Care Mobile Application (ELDERA). '
    'Version 1.0 was written in PSM 1 before development. Version 2.0 follows the FYP2 SDD template and describes the design as it '
    'was built and tested in PSM 2: the layered architecture and its components, the package, class and sequence diagrams of the '
    'twelve modules, the database of sixteen tables with its data dictionary, the user interface with real screen images, and the '
    'requirements matrix that traces every use case of SRS Version 2.0 to the design. Design decisions that did not change are kept as '
    'in Version 1.0; the changes are listed in Appendix A.')
d.label('b.   Target Audience')
d.p('This SDS is intended for the following audiences:')
d.bullets([P1(1718), P1(1719), P1(1720)])
d.label('c.   Project Team Members')
d.table([['Name', 'Role', 'Assigned Modules'], [AUTHOR, 'Developer / Designer', 'All modules (P001 to P012)'],
         ['Mr. Sasan Sarbast', 'Project Supervisor', 'Review and guidance']], [5, 5, 6])
d.label('d.   Version Control History')
d.table([['Version', 'Primary Author(s)', 'Description of Version', 'Date Completed'],
         ['1.0', AUTHOR, 'Initial Submission', '06/06/2026'],
         ['2.0', AUTHOR, 'PSM 2 design in the FYP2 template: layered architecture, twelve module packages with class and sequence '
                         'diagrams, sixteen-table database and data dictionary, screen images, requirements matrix', '22/11/2026']],
        [1.8, 3.6, 8.0, 2.6])
d.page_break()
d.title('Table of Contents')
d.toc()

# ===================================================================== 1. Introduction
d.new_section()
d.footer_page_numbers(2)
d.h1('Introduction', newpage=False)
d.h(2, '1.1 Purpose')
d.p(P1(1717).replace('guide the implementation phase of the project', 'document the implementation completed in PSM 2'))
d.bullets([P1(1718), P1(1719), P1(1720)])
d.h(2, '1.2 Scope')
d.p(fix(P1(1723)) + ' The application is named ELDERA.')
d.p('The application provides the following core functionalities: user registration and authentication (with password reset), '
    'service request management, companionship requests, emergency SOS alerts (with a text message when there is no internet), '
    'medication management and reminders, family monitoring, a daily mood check-in, blood pressure and blood sugar records, real-time '
    'notifications, basic chat and communication, caregiver rating, a rule-based AI caregiver recommendation and a rule-based AI '
    'wellbeing insight that alerts the family.')
d.p('The system does not include real-time medical monitoring devices, integration with external healthcare or hospital systems, or '
    'advanced machine learning capabilities. The AI functionality is limited to two rule-based approaches implemented within the backend '
    'logic, the caregiver recommendation and the wellbeing risk score, both with fixed, explainable weights.')
d.h(2, '1.3 Definitions, Acronyms and Abbreviations')
d.table_caption('Definitions, Acronyms and Abbreviations')
g = [[r[0][0], r[1][0]] for r in T1(1753)]
g += [['APK', 'Android Package — the installation file of an Android application'],
      ['Compose', 'Jetpack Compose — Android\'s toolkit for building the user interface in Kotlin code'],
      ['CR', 'Change Request — a design change recorded during PSM 2 implementation'],
      ['DTO', 'Data Transfer Object — the JSON shape of a request or response'],
      ['MVVM', 'Model-View-ViewModel — the Android architecture pattern used: each screen has a ViewModel that holds its state'],
      ['P001', 'Package code of a module in this SDS (P001 to P012)'],
      ['Repository', 'A class that hides where data comes from: on Android it calls the API, on the server it runs SQL'],
      ['Retrofit', 'Android library that turns the REST API into a Kotlin interface (ElderaApi)'],
      ['Socket.IO', 'Library for real-time, two-way messages between the app and the server'],
      ['zod', 'JavaScript library that validates every request body against a schema']]
d.table(g, [3.2, 12.8])
d.h(2, '1.4 References')
d.table_caption('References')
refs = [[r[0][0], r[1][0]] for r in T1(1749)]
refs[1][1] = f'{AUTHOR} (2026). Software Requirements Specification Version 2.0: Smart Elder Care Mobile Application. Universiti Teknologi Malaysia'
n = len(refs)
refs += [[str(n), f'{AUTHOR} (2026). Software Design Specification Version 1.0: Smart Elder Care Mobile Application. Universiti Teknologi Malaysia'],
         [str(n + 1), 'Google (2026). Guide to app architecture (MVVM, UI layer, data layer). https://developer.android.com/topic/architecture'],
         [str(n + 2), 'Google (2026). Firebase Cloud Messaging documentation. https://firebase.google.com/docs/cloud-messaging'],
         [str(n + 3), 'Socket.IO (2026). Socket.IO documentation. https://socket.io/docs/'],
         [str(n + 4), 'Satzinger, J., Jackson, R. and Burd, S. (2011). Systems Analysis and Design in a Changing World (6th ed.). Cengage Learning']]
d.table(refs, [1.2, 14.8])
d.h(2, '1.5 System Overview')
d.p(P1(1727))
d.p(P1(1728).replace('is to be practised by the developer during', 'was practised by the developer during').replace('serves as', 'served as'))
d.p('This SDS is organised into seven sections. Section 1 introduces the document. Section 2 describes the architectural style, the '
    'component model and the use case diagram. Section 3 describes each of the twelve modules with its package diagram, class diagram, '
    'method descriptions and sequence diagrams. Section 4 describes the data design and the data dictionary. Section 5 presents the user '
    'interface design with the page navigation and the screen images. Section 6 gives the requirements matrix, and Section 7 the appendices.')
d.p(P1(1757))
d.table_caption('Design Stakeholders and Their Concerns')
st = [[r[0][0], r[1][0]] for r in T1(1759)]
st[1][1] += '; read-aloud and pictures for users who cannot read; daily mood question'
st[3][1] += '; wellbeing score with its reasons and early alerts'
d.table(st, [4, 12])

# ===================================================================== 2. Architecture
d.h1('System Architectural Design')
d.p('This section describes the architectural style of the Smart Elder Care Mobile Application and the reasons for choosing it, the '
    'component model, and the use case diagram of SRS Version 2.0.')
d.h(2, '2.1 Architecture Style and Rationale')
d.p(P1(1776))
d.p('The major design constituents are:')
d.bullets(['Presentation Layer — the Android mobile client (Kotlin, Jetpack Compose) with a screen, a ViewModel and a repository for each feature',
           'Business Logic Layer — the Node.js/Express.js backend server with routes, services, the AI recommendation engine, the AI wellbeing model, the notifier and the scheduled jobs',
           'Data Layer — the MySQL database with sixteen tables, reached only through the backend repositories',
           'External Services — Firebase Cloud Messaging for push notifications, the Brevo email API for password reset codes and the mobile network for the offline SOS text message'])
d.p('Within each tier a layered style is used, so that every layer has one job and can be tested on its own:')
d.bullets(['**Android (MVVM + Repository):** Screen (Compose) → ViewModel (holds the screen state as a StateFlow) → Repository → ElderaApi (Retrofit). Dependencies are created in one place (AppContainer), so ViewModels and repositories can be tested with fake classes.',
           '**Backend (layered):** route → validation (zod) and authentication/role check (JWT, RBAC) → service (business rules) → repository (parameterised SQL) → MySQL. Errors have one format, { error: { code, message, details } }.',
           '**Real time:** besides REST, a Socket.IO connection delivers chat messages and notifications at once while the app is open; FCM delivers them when it is closed.'])
d.p('**Rationale.** A three-tier client-server architecture keeps all business rules and data on the server, so all roles see the same data '
    'and access can be checked in one place. It fits a mobile client that is often offline: only medication reminders and the SOS text '
    'message run on the phone itself. The layered split inside each tier made each part easy to test (261 automated backend tests and '
    'Android unit tests) and easy to change during the four Sprints, for example when the recommendation weights changed (CR-04).')
d.figure(dia('sdd_architecture'), 'System Architecture Diagram', max_h=12)
d.h(2, '2.2 Component Model')
d.p(P1(1784).replace('four major subsystems', 'four major subsystems, shown in Figure 2.2')
    .replace('executes the rule-based AI caregiver recommendation algorithm', 'executes the rule-based AI caregiver recommendation and wellbeing algorithms')
    .replace('and notifications.', 'notifications, mood answers, health readings and wellbeing alerts.')
    .replace('Firebase Cloud Messaging serves as an external service', 'Firebase Cloud Messaging and the Brevo email API serve as external services')
    .replace('for delivering real-time push notifications to all user types.', 'for delivering push notifications to all user types and password reset codes.'))
d.p(P1(1785) + ' Real-time chat messages and notifications also use a Socket.IO (WebSocket) connection over the same HTTPS address.')
d.figure(dia('sdd_component_model'), 'Component Model', max_h=13)
d.h(2, '2.3 Use Case Diagram')
d.p(P1(1770).replace('medication reminders, chat, and profile management', 'medication, health readings, the mood check-in, chat, rating and profile management')
    .replace('monitor their elderly relatives, receive notifications', 'link to and monitor their elderly relatives, see the wellbeing insight, receive notifications'))
d.figure(os.path.join(HERE, 'diagrams', 'png', 'use_case_diagram.png'), f'Use Case Diagram of {NAME}', max_h=20)

# ===================================================================== 3. Modules
d.h1('Detailed Description of Components')
d.p('This section describes each module of the system. Every module of the SRS (Section 3.2 of SRS Version 2.0) is one subsystem with '
    'one package (P001 to P012). For every package the section gives the package diagram, the class diagram with the real classes of the '
    'code, the description of the main methods, and the sequence diagram of each use case.')
d.h(2, '3.1 Complete Package Diagram')
d.p('The Structure viewpoint documents the internal organization of the Smart Elder Care Mobile Application in terms of packages and their '
    'dependencies. Figure 3.1 shows the packages of the Android application and of the backend server. In the Android application, '
    'ui.navigation opens the screens of ui.screens; the screens use ui.components and call the repositories of data.repository, which use '
    'data.remote (ElderaApi) and data.local (the saved login). In the backend, every request passes the middleware (authentication, '
    'roles, validation) before it reaches a module; the modules use the repositories for SQL and the notifications package for '
    'notifications. Only the repositories reach the MySQL database.')
d.figure(dia('sdd_package_overview'), f'Subsystems (Packages) of {NAME}', max_h=14)
d.h(2, '3.2 Detailed Description')
d.p('For each subsystem there is one package diagram, one class diagram and one sequence diagram per use case. Class diagrams show the '
    'Android classes (ViewModel, repository, API interface) on top and the backend classes (router, service, SQL repository) below; the '
    'dashed arrows are dependencies. Sequence diagrams are the system sequence diagrams of SRS Version 2.0.')
sd_no = 0
for i, (code, m) in enumerate(MODULES.items(), 1):
    d.h(3, f'3.2.{i} Subsystem <{m["name"]}>')
    names = ', '.join(f"{u} {UC[u]['name']}" for u in m['ucs'])
    d.h(4, f'3.2.{i}.1 {code}: Package <{m["name"].replace(" Module", "")}>')
    d.p(f'Package {code} implements the use cases {names}. On Android its screens are in {m["android_pkg"]}; on the server its code is in '
        f'{m["backend_pkg"]}. Figure 3.{d.fig + 1} shows the package and its dependencies.')
    d.figure(dia(f'sdd_pkg_{code.lower()}'), f'Package Diagram of {code} <{m["name"]}>', max_h=9)
    d.h(4, f'3.2.{i}.2 Class Diagram')
    d.figure(dia(f'sdd_cls_{code.lower()}'), f'Class Diagram of {code} <{m["name"]}>', max_h=19)
    d.table_caption(f'Methods of {code} <{m["name"]}>')
    d.table([['Method', 'Algorithm / pseudocode']] + [[a, b] for a, b in m['methods']], [4.6, 11.4])
    if code == 'P003':
        d.p(P1(1893))
        d.p(P1(1894))
        d.figure(os.path.join(HERE, 'diagrams', 'png', 'state_service_request.png'), 'State Machine Diagram of ServiceRequest', max_h=16)
    if code == 'P004':
        d.p(P1(1916))
        d.p('The most significant algorithm in the system is the rule-based AI caregiver recommendation algorithm, which applies '
            'filtering, weighted scoring, ranking and prioritization to match elderly users with the most suitable available caregiver. '
            'Compared with Version 1.0, availability became a filter instead of a weight, because every caregiver that passes the filter '
            'is available (CR-04). The weights of the remaining criteria were re-normalised to 100 %:')
        d.table_caption('Weights of the Recommendation Criteria')
        d.table([['Criteria', 'Weight (Version 1.0)', 'Weight (Version 2.0)', 'Normalised value (0 to 1)'],
                 ['Availability', '30 %', 'filter (available, not busy)', '-'],
                 ['Proximity to elderly user', '30 %', '42.86 %', '1 − distance / 10 km'],
                 ['Service rating', '25 %', '35.71 %', 'average rating / 5 (0.6 without ratings)'],
                 ['Years of experience', '15 %', '21.43 %', 'min(years, 20) / 20']], [4.2, 3.2, 3.8, 4.8])
    if code == 'P006':
        d.figure(os.path.join(HERE, 'diagrams', 'png', 'state_sos_alert.png'), 'State Machine Diagram of SOSAlert', max_h=9)
    if code == 'P011':
        d.table_caption('Weights of the Wellbeing Risk Score')
        d.table([['Factor', 'Weight', 'Value (0 to 1)'],
                 ['Mood', '30', '("Not well" days + 0.3 × "Okay" days) in the last 3 days ÷ 3'],
                 ['Medicines', '25', 'missed doses ÷ due doses in the last 3 days'],
                 ['SOS', '15', 'alerts in the last 7 days that were not cancelled ÷ 2 (at most 1)'],
                 ['Application use', '15', '0 if used in the last 24 h, 0.5 for 24 to 48 h, 1 for longer'],
                 ['Health readings', '15', 'out-of-range readings ÷ readings in the last 3 days'],
                 ['Level', '-', 'Low below 30, Medium 30 to 59, High 60 and above']], [3.4, 1.8, 10.8])
    d.h(4, f'3.2.{i}.3 Sequence Diagrams')
    for k, u in enumerate(m['ucs']):
        sd_no += 1
        sd, _ = pictures(u)
        d.p(f"{'abcdefgh'[k]}) SD{sd_no:03d}: Sequence diagram for {UC[u]['name']} ({u})", bold=True, align='left', keep=True, after=2)
        d.figure(pic(sd), f"Sequence Diagram of <{UC[u]['name']}>", max_h=19)

# ===================================================================== 4. Data design
d.h1('Data Design')
d.h(2, '4.1 Data Description')
d.p(P1(1806))
d.p('In Version 1.0 the database had seven entities. During PSM 2 it grew to sixteen tables (CR-01 to CR-41): the medication reminder '
    'became three tables (medicine, daily times and dose log), family links became a separate many-to-many table with the elderly user\'s '
    'approval, and tables were added for ratings, device tokens, password reset codes, mood answers, health readings and wellbeing alerts. '
    'The single User table with a user type (Version 1.0) was kept. Integrity is enforced in the database itself with primary, unique and '
    'foreign keys and CHECK constraints (for example a rating from 1 to 5 and a score from 0 to 100). All times are stored in UTC.')
TDESC = {'users': 'All accounts of the four roles; role fields are used only by that role (CHECK constraints)',
         'password_reset': 'Single-use password reset codes (only the hash is stored)', 'family_link': 'Link between a family member and an elderly user, approved by the elderly user',
         'service_request': 'Service and companionship requests with their status', 'caregiver_recommendation': 'Top-5 caregivers of a request with score, rank and offer status',
         'caregiver_rating': 'One 1 to 5 star rating per completed request', 'sos_alert': 'Emergency alerts with location and status',
         'medication': 'Medicines of an elderly user', 'medication_schedule': 'Daily reminder times of a medicine', 'medication_log': 'Taken or missed result of each dose',
         'notification': 'Every notification sent to a user', 'chat_message': 'Chat messages between two users', 'device_token': 'FCM tokens of the user\'s phones',
         'mood_checkin': 'The elderly user\'s mood answer for each day', 'wellbeing_alert': 'Wellbeing and no news alerts already sent (once a day)',
         'health_reading': 'Blood pressure and blood sugar readings with their status'}
T = schema.tables()
d.table_caption('Tables of the Database')
d.table([['Table', 'Description']] + [[t, TDESC[t]] for t in T], [4.4, 11.6])
d.figure(dia('sdd_erd'), 'Entity Relationship Diagram (ERD)', max_h=20)
d.h(2, '4.2 Data Dictionary')
d.p('The data dictionary lists every table in alphabetical order with its attributes, data types, keys and descriptions. It is generated '
    'from the database script (database/init/01_schema.sql), so it matches the implemented database exactly.')
COMMON = {'created_at': 'Time the row was created', 'updated_at': 'Time the row was last changed', 'name': 'Full name',
          'email': 'Email address, used for login', 'phone_number': 'Phone number, can be used for login', 'address': 'Address (text)',
          'latitude': 'GPS latitude', 'longitude': 'GPS longitude', 'status': 'Current status', 'is_active': '1 = active, 0 = deactivated',
          'is_read': '1 when the receiver has read it', 'content': 'Text of the message', 'sent_at': 'Time it was sent',
          'message': 'Text of the notification', 'title': 'Title of the notification', 'type': 'Kind of record',
          'relationship': 'How the family member is related (Son, Daughter, ...)', 'requested_at': 'Time of the request',
          'responded_at': 'Time of the answer', 'score': 'Score from 0 to 100', 'stars': 'Rating from 1 to 5', 'comment': 'Optional comment',
          'dosage': 'Dose, e.g. 1 capsule', 'instructions': 'Optional instructions', 'description': 'Optional description',
          'medical_notes': 'Medical notes (elderly user)', 'emergency_contact_name': 'Emergency contact name (elderly user, optional)',
          'emergency_contact_phone': 'Emergency contact phone (elderly user)', 'experience_years': 'Years of experience (caregiver)',
          'specialization': 'Area of care (caregiver)', 'is_available': 'Caregiver is available for requests', 'approval_status': 'Caregiver approval: pending, approved, rejected',
          'rating_avg': 'Average rating of the caregiver', 'rating_count': 'Number of ratings of the caregiver', 'admin_permissions': 'Level of administrative access',
          'profile_photo': 'Path of the profile photo', 'user_type': 'Role: elderly, caregiver, family or admin', 'scheduled_at': 'Date and time of the service',
          'duration_minutes': 'Duration of the service in minutes', 'request_type': 'service or companionship', 'service_category': 'Service type (service requests)',
          'activity': 'Activity (companionship requests)', 'started_at': 'Time the service started', 'completed_at': 'Time the service was completed',
          'cancelled_at': 'Time it was cancelled', 'rank_position': 'Rank 1 to 5 in the recommendation', 'distance_km': 'Distance to the request in km',
          'offer_status': 'waiting, offered, accepted, declined or expired', 'offered_at': 'Time the request was offered', 'generated_at': 'Time the recommendation was made',
          'alert_time': 'Time the alert was sent', 'resolved_at': 'Time the alert was handled', 'time_of_day': 'Reminder time (phone\'s local time)',
          'scheduled_for': 'Date and time of the dose', 'reminder_count': 'Reminders shown for the dose', 'snooze_count': 'Times the reminder was snoozed',
          'acknowledged_at': 'Time the user answered', 'recorded_at': 'Time it was recorded on the server', 'fcm_token': 'Firebase token of a phone',
          'checkin_date': 'Day of the answer (phone\'s date)', 'mood': 'good, okay or not_well', 'kind': 'Kind of record', 'alert_date': 'Day of the alert (local)',
          'level': 'medium or high', 'reasons': 'Plain sentences that explain the score', 'systolic': 'Top blood pressure number (mmHg)',
          'diastolic': 'Bottom blood pressure number (mmHg)', 'sugar': 'Blood sugar (mg/dL)', 'sugar_context': 'fasting, after_meal or random',
          'is_abnormal': '1 when the reading is out of range', 'note': 'Optional note', 'measured_at': 'Time of the measurement', 'expires_at': 'Time the code expires',
          'attempts': 'Wrong attempts so far', 'used_at': 'Time the code was used', 'code_hash': 'HMAC-SHA256 hash of the 6-digit code',
          'username': 'Login name', 'password_hash': 'bcrypt hash of the password', 'last_active_at': 'Last use of the app (wellbeing)'}


def describe(t, c):
    if c['pk']: base = 'Primary key'
    elif c['fk']: base = f"Foreign key to {c['fk'][0]}.{c['fk'][1]}"
    else: base = COMMON.get(c['name'], '')
    extra = c['comment'][:1].upper() + c['comment'][1:] if c['comment'] else ''
    return '; '.join(x for x in (base, extra) if x) or '-'


for t in sorted(T):
    d.table_caption(f'Data Dictionary of <{t}>')
    rows = [['Attribute', 'Type', 'Null', 'Key', 'Description']]
    for c in T[t]['columns']:
        key = 'PK' if c['pk'] else 'FK' if c['fk'] else 'UQ' if c['unique'] else ''
        typ = c['type'] if len(c['type']) < 34 else c['type'][:31] + '...)'
        rows.append([c['name'], typ.replace(',', ', '), 'Yes' if c['null'] else 'No', key, describe(t, c)])
    d.table(rows, [3.6, 3.8, 1.1, 1.1, 6.4], size=8)

# ===================================================================== 5. User interface
d.h1('User Interface Design')
d.h(2, '5.1 Overview of User Interface')
d.p(P1(1958).replace('using a blue and white color scheme, large fonts, clear icons, and minimal navigation steps',
                     'using a fresh green and white colour scheme, large fonts, line icons with a light-green square, faint background circles and minimal navigation steps'))
d.p(P1(1959).replace('using their registered email and password', 'using their email, phone number or username and password').replace(
    'by selecting their role and providing their personal details.', 'by selecting their role and providing their personal details; a forgotten password can be reset with a code sent by email.'))
d.p(P1(1960).replace('medication reminders, and chat', 'medication, My Health, the mood check-in, chat and My Family').replace(
    'through the family monitoring dashboard', 'through the family monitoring dashboard, including the wellbeing score,'))
d.p('Elderly user screens also have speaker buttons that read the content aloud and microphone buttons for voice typing, every choice '
    'is shown as a picture, and the SOS alert is sent by holding the button for 3 seconds. The page navigation of each role is shown in '
    'Figures 5.1 to 5.4.')
for role, label in (('elderly', 'Elderly User'), ('caregiver', 'Caregiver'), ('family', 'Family Member'), ('admin', 'Administrator')):
    d.figure(dia(f'sdd_nav_{role}'), f'Page Navigation Design — {label}', max_h=9)
d.h(2, '5.2 Screen Images')
d.p('The following figures show the real screens of the implemented application (release 1.0.4 on Android 17), organised by user role. '
    'Version 1.0 contained drawn prototypes; Version 2.0 shows the screens as built.')
S = lambda n: os.path.join(SHOTS, n + '.png')
groups = [('Common and Elderly User Screens', [('s1-app-login', 'Login'), ('s1-app-register-role', 'Registration: role'), ('s2-app-elderly-home', 'Elderly User Dashboard'),
                                              ('s2-app-request-form', 'Service Request'), ('s2-app-recommendations', 'AI Caregiver Recommendation'), ('s2-app-my-requests', 'My Requests'),
                                              ('s3-app-sos-confirm', 'Emergency SOS (press and hold)'), ('s3-app-sos-sent', 'Alert Status'), ('cr40-app-offline-sms', 'SOS sent by text message'),
                                              ('s3-app-med-list', 'Medication List'), ('s3-app-med-fullscreen', 'Medication Reminder'), ('cr41-app-my-health', 'My Health'),
                                              ('s3-app-chat-elderly', 'Chat Conversation'), ('s4-app-my-family', 'My Family'), ('s1-app-forgot-1', 'Forgot Password')]),
          ('Caregiver Screens', [('s1-app-caregiver-home', 'Caregiver Dashboard'), ('s2-app-caregiver-offers', 'New Requests'), ('s3-app-sos-alert', 'Emergency alert (helper)')]),
          ('Family Member Screens', [('s4-app-family-home', 'Family Dashboard'), ('s4-app-family-dashboard', 'Relative\'s page'), ('cr39-app-wellbeing', 'Wellbeing card'),
                                     ('s4-app-link-form', 'Link relative'), ('cr41-app-family-health', 'Health readings (family)')]),
          ('Administrator Screens', [('s1-app-admin-users', 'Administrator Panel: Users'), ('s1-app-admin-pending', 'Pending caregivers'), ('s4-app-admin-requests', 'Request monitoring')])]
for title, shots in groups:
    d.p(title, bold=True, align='left', keep=True)
    d.image_grid([(S(n), c) for n, c in shots if os.path.exists(S(n))], cols=3, height_cm=9.0)

# ===================================================================== 6. Requirements matrix
d.h1('Requirements Matrix')
d.p('Table 6.1 traces every use case of SRS Version 2.0 to the package that implements it, and Table 6.2 to its sequence diagram in this SDS.')
codes = list(MODULES)
d.table_caption('Use Case versus Package')
order = sorted(UC)
d.table([[''] + codes] + [[u] + ['X' if u in MODULES[c]['ucs'] else '' for c in codes] for u in order],
        [1.6] + [1.2] * len(codes), size=8)
d.table_caption('Use Case versus Sequence Diagram')
sdmap, n = {}, 0
for c in codes:
    for u in MODULES[c]['ucs']:
        n += 1; sdmap[u] = (f'SD{n:03d}', c)
d.table([['Use Case', 'Name', 'Sequence Diagram', 'Package']] + [[u, UC[u]['name'], sdmap[u][0], sdmap[u][1]] for u in order], [2.2, 6.8, 3.5, 3.5])

# ===================================================================== 7. Appendices
d.h1('Appendices')
d.h(2, 'Appendix A: Changes from Version 1.0')
d.table([['Item', 'Version 1.0', 'Version 2.0', 'CR'],
         ['Template', 'IEEE 1016 viewpoints (PSM 1)', 'FYP2 SDD template: architecture, modules, data, interface, requirements matrix', '-'],
         ['Architecture', 'Three tiers with controllers', 'Three tiers; MVVM + Repository on Android; routes → services → repositories on the server; Socket.IO', 'CR-16, CR-18'],
         ['Components', 'Seven controllers, AI recommendation engine', 'Twelve backend modules, recommendation engine and wellbeing model, notifier, scheduled jobs', 'CR-30, CR-39'],
         ['Class design', 'Seven entity classes', 'Real classes per module (ViewModel, repository, API, router, service, SQL repository)', '-'],
         ['Database', 'Seven entities; text location; isApproved boolean; linkedElderlyID', 'Sixteen tables; GPS lat/lng; approval_status; family_link many-to-many; new tables', 'CR-01 to CR-41'],
         ['Recommendation', 'Four weights incl. availability', 'Availability as filter, 10 km radius, three re-normalised weights, Top-5', 'CR-04'],
         ['User interface', 'Blue and white prototypes', 'Green design A, line icons, read-aloud, real screen images', 'CR-21 to CR-37'],
         ['Technology', 'Node.js 14+, MySQL 8.0', 'Node.js 24 LTS, Express 5, MySQL 8.4, cloud deployment (Railway)', 'CR-43']], [3, 4.2, 6.6, 2.2])
d.h(2, 'Appendix B: REST API Endpoints')
d.p('The complete list of endpoints, with the request and response formats and the error codes, is kept with the source code in '
    'backend/API.md. Table 3.3 of SRS Version 2.0 summarises the API groups.')

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'SDD_v2.0.docx')
d.save(out)
print('saved', out, '| missing diagrams:', d.missing)
