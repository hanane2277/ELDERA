# Chapter 5 (new in FYP2): Implementation and Testing.
# CH5 is the whole chapter in order. Paragraphs ('p') are new writing for the student to humanize; figures and tables
# come from the project (screenshots in docs/screenshots, test results) and need no humanizing.
#   python ch5_text.py <output.docx>
import sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor


CH5 = [
    ('h1', 'IMPLEMENTATION AND TESTING'),
    ('h2', 'Introduction'),
    ('p', 'P1', 'This chapter describes how the Smart Elder Care Mobile Application was implemented and tested during PSM 2. The design '
                'in Chapter 4 was built in four Scrum Sprints: user management, care services, communication and safety, and '
                'monitoring and release. The chapter first describes the development environment. It then explains the coding of the '
                'main functions of the system with extracts of the source code, and presents the interfaces of the main functions for '
                'each user role. The changes made to the PSM 1 design during implementation are then summarised. Finally, the chapter '
                'presents the testing of the system: automated unit and integration testing, black-box testing with equivalence '
                'partitioning and boundary value analysis, and user acceptance testing with representative users.'),

    ('h2', 'Development Environment'),
    ('p', 'P2', 'The application was developed on a Windows 11 laptop with the hardware and software listed in Table 3.1 and Table 3.2. '
                'The Android application was written in Kotlin with Jetpack Compose in Android Studio and was run on the Android '
                'Emulator (Android 17, API level 37) and on physical Android phones. The back end was written in JavaScript with '
                'Node.js 24 and Express 5 in Visual Studio Code. During development, the MySQL 8.4 database ran in a Docker container, '
                'so that the same database, with all its tables and the first administrator account, could be created again with one '
                'command. Figure 5.1 to Figure 5.3 show the development environment.'),
    ('fig', 'Android Studio with the Project and the Emulator', ['env-android-studio']),
    ('fig', 'MySQL Database Running in Docker Desktop', ['env-docker-mysql']),
    ('fig', 'Back-end Server Started and Connected to the Database', ['env-backend-running']),
    ('p', 'P3', 'At the end of Sprint 4 the back end and the database were deployed on the Railway cloud platform, and the Android '
                'application was built as a signed release file (APK, version 1.0.4) that connects to the online server. As a result, '
                'the application can be installed on any Android phone with Android 8.0 or later and used from any place with an '
                'internet connection, without a computer running in the background. This version was used for the screenshots in '
                'this chapter and for user acceptance testing.'),

    ('h2', 'Coding of System Main Functions'),
    ('p', 'P4', 'The source code is divided into three parts that follow the three-tier architecture of Chapter 4: the Android '
                'application (presentation layer), the Node.js back end (business logic layer) and the MySQL database script (data '
                'layer). The client and the server communicate through a RESTful API secured with JSON Web Tokens, and through a '
                'Socket.IO connection for real-time messages. This section explains the code of the main functions.'),
    ('h3', 'Back-end Structure'),
    ('p', 'P5', 'The back end uses a layered structure, shown in Figure 5.4. Each request passes through a route, which defines the '
                'address of the endpoint; a validation step, which checks the input; an authentication and role check; a service, '
                'which contains the business rules; and a repository, which runs parameterised SQL statements on the database. Every '
                'feature (for example authentication, requests, SOS, medications or wellbeing) has its own module with these layers. '
                'Because every layer has one job, each layer could be tested and changed on its own during the Sprints.'),
    ('fig', 'Folder Structure of the Back End', ['s1-be-structure']),
    ('h3', 'Authentication and Role-Based Access Control'),
    ('p', 'P6', 'Figure 5.5 shows the authentication middleware. After a successful login, the server creates a JSON Web Token (JWT) '
                'that contains the user\'s identifier and role. The mobile application sends this token with every request, and the '
                'middleware checks it before any other code runs. The authorize function then checks that the role of the user is '
                'allowed to use the endpoint, so that, for example, only an administrator can approve caregivers. Figure 5.6 shows the '
                'authentication service. A user can log in with an email address, phone number or username, and the password is '
                'compared with its bcrypt hash; the password itself is never stored. When a user forgets the password, the service '
                'creates a six-digit code that is valid for 15 minutes, stores only its hash and sends the code by email.'),
    ('fig', 'JWT Authentication and Role Check (auth.js)', ['s1-be-auth-middleware-1', 's1-be-auth-middleware-2']),
    ('fig', 'Registration, Login and Password Reset Service (auth.service.js)', ['s1-be-auth-service-1', 's1-be-auth-service-2']),
    ('h3', 'Rule-Based AI Caregiver Recommendation'),
    ('p', 'P7', 'The caregiver recommendation (UC007) is the first rule-based AI function of the system, shown in Figure 5.7. It works '
                'in four steps. First, hard rules filter the caregivers: only approved, active and available caregivers who are not '
                'busy at the requested time are considered, and the distance between the caregiver and the place of the service is '
                'calculated from their GPS positions with the Haversine formula, so that only caregivers within 10 km remain. Second, '
                'each caregiver receives a score from 0 to 100. Proximity counts for 42.86 %, rating for 35.71 % and experience for '
                '21.43 %; these are the PSM 1 weights of 30, 25 and 15 re-normalised after availability became a filter. A caregiver '
                'without ratings yet is treated as average, and experience counts up to 20 years. Third, the caregivers are ranked by '
                'score, and equal scores are ordered by the higher rating and then by the shorter distance. Finally, the five best '
                'caregivers are returned to the elderly user and stored with the request. For example, a caregiver who is 2 km away, '
                'has a rating of 4.5 stars and 8 years of experience receives a score of 75.'),
    ('fig', 'Recommendation Engine: Distance, Weighted Score and Ranking (recommendation.js)', ['s2-be-recommendation-1', 's2-be-recommendation-2']),
    ('p', 'P8', 'Storing the ranked list made it possible to forward a request automatically (Figure 5.8). When the selected caregiver '
                'declines a request, or does not answer within 30 minutes, the service offers the request to the next caregiver in the '
                'list and notifies the elderly user, so the elderly user does not have to choose again. A background job checks every '
                'minute for offers that have not been answered.'),
    ('fig', 'Automatic Forwarding to the Next Caregiver (requests.service.js)', ['s2-be-forward']),
    ('h3', 'Emergency SOS Alert and Offline Text Message'),
    ('p', 'P9', 'When the elderly user holds the SOS button for three seconds, the application sends the alert with the current GPS '
                'location to the server. Figure 5.9 shows how the server decides who must be told: the caregivers who are currently '
                'assigned to the elderly user, the available caregivers within 10 km, and all approved family members. If the same '
                'user presses SOS again while an alert is still active, the existing alert is returned, so nobody is notified twice. '
                'If the phone has no internet connection, the alert cannot reach the server. In this case the application sends a '
                'text message (SMS) with the elderly user\'s name, address and a map link directly to the emergency contact, as shown '
                'in Figure 5.10.'),
    ('fig', 'Choosing the Receivers of an SOS Alert (sos.service.js)', ['s3-be-sos-recipients-1', 's3-be-sos-recipients-2']),
    ('fig', 'Emergency Text Message When There Is No Internet (EmergencySms.kt)', ['cr40-and-offline-sms-1', 'cr40-and-offline-sms-2']),
    ('h3', 'Medication Reminders'),
    ('p', 'P10', 'Medication reminders had to ring at the right minute even without an internet connection. For this reason the '
                 'reminders are scheduled on the phone itself with exact alarms of the Android system (Figure 5.11), using the '
                 'medicines and times saved on the server. When a reminder rings, a full-screen page shows the medicine and reads it '
                 'aloud. If the elderly user does not answer, the reminder rings again after 15 minutes; if the second reminder is '
                 'also not answered, the dose is recorded as missed. The answers are saved on the phone and sent to the server when '
                 'the phone is online. On the server, a missed dose is recorded and the linked family members are notified (Figure '
                 '5.12).'),
    ('fig', 'Scheduling Reminders on the Phone (Reminders.kt)', ['s3-and-reminder-scheduler-1', 's3-and-reminder-scheduler-2', 's3-and-reminder-scheduler-3']),
    ('fig', 'Recording a Dose and Notifying the Family of a Missed Dose (medications.service.js)', ['s3-be-med-log']),
    ('h3', 'Real-Time Chat and Notifications'),
    ('p', 'P11', 'All notifications of the system are created by one function, shown in Figure 5.13. The notification is first saved in '
                 'the database, so it always appears in the notification list of the application. It is then sent immediately '
                 'through Socket.IO if the user has the application open, and through Firebase Cloud Messaging as a push '
                 'notification if the application is closed. Chat messages use the same Socket.IO connection (Figure 5.14): the '
                 'connection is accepted only with a valid JWT, each message is saved and delivered to both sides at once, and the '
                 'sender receives a confirmation. Users may chat only with the people they are connected with, for example an elderly '
                 'user with approved family members and with caregivers who have had a request with them.'),
    ('fig', 'One Function for All Notifications (notifier.js)', ['s3-be-notifier']),
    ('fig', 'Real-Time Connection with Socket.IO (socket.js)', ['s3-be-socket-1', 's3-be-socket-2']),
    ('h3', 'AI Wellbeing Insight and Health Readings'),
    ('p', 'P12', 'The second rule-based AI function is the wellbeing insight (Figure 5.15). It combines five kinds of everyday '
                 'information into one risk score from 0 to 100: the mood answers of the last three days (weight 30), the missed '
                 'medicine doses of the last three days (25), SOS alerts in the last seven days (15), the time since the application '
                 'was last used (15), and the share of health readings out of the normal range in the last three days (15). Each '
                 'factor is first turned into a value between 0 and 1 and then multiplied by its weight. A score below 30 is Low, from '
                 '30 to 59 Medium, and 60 or more High. Because every point of the score comes from one factor, the model also writes '
                 'a plain sentence for each factor that adds points, for example "Said Not well on 2 of the last 3 days", so the '
                 'family can see why the score is high. A machine learning model was not used, because there was no data to train it '
                 'and because the family must be able to understand and trust the alert.'),
    ('fig', 'Explainable Wellbeing Score (wellbeing.model.js)', ['cr39-be-wellbeing-model-1', 'cr39-be-wellbeing-model-2']),
    ('p', 'P13', 'A background job on the server calculates the score for every elderly user every 15 minutes (Figure 5.16). When the '
                 'level is Medium or High, the approved family members receive a wellbeing alert with the reasons, at most once a '
                 'day, and once more on the same day only if the level rises to High. The same job sends a "no news" alert when an '
                 'elderly user has neither opened the application nor answered the mood question by 12:00. Blood pressure and blood '
                 'sugar readings are classified as Low, Normal or High with fixed limits for home use (Figure 5.17), and the family is '
                 'notified of a reading that is out of range.'),
    ('fig', 'Wellbeing and "No News" Alerts (wellbeing.service.js)', ['cr39-be-wellbeing-alerts-1', 'cr39-be-wellbeing-alerts-2']),
    ('fig', 'Classification of Health Readings (health.service.js)', ['cr41-be-health-1', 'cr41-be-health-2']),
    ('h3', 'Android Application: MVVM and Repository'),
    ('p', 'P14', 'The Android application follows the Model-View-ViewModel (MVVM) pattern with a repository for every feature. The '
                 'repository (Figure 5.18) is the only part that talks to the server: it calls the RESTful API through Retrofit and '
                 'turns every answer or error into one result type. The ViewModel (Figure 5.19) holds the state of a screen, checks '
                 'the input and calls the repository, and the screen (Figure 5.20) is written in Jetpack Compose and only shows the '
                 'state and passes the user\'s actions to the ViewModel. With this separation the ViewModels and repositories could '
                 'be tested with automated tests without a phone.'),
    ('fig', 'Repository Layer (AuthRepository.kt)', ['s1-and-repository-1', 's1-and-repository-2']),
    ('fig', 'ViewModel Layer (LoginViewModel.kt)', ['s1-and-viewmodel-1', 's1-and-viewmodel-2']),
    ('fig', 'View Layer in Jetpack Compose (LoginScreen.kt)', ['s1-and-screen-1', 's1-and-screen-2']),

    ('h2', 'Interfaces of System Main Functions'),
    ('p', 'P15', 'This section presents the screens of the implemented application (release 1.0.4). Compared with the PSM 1 prototypes '
                 'in Chapter 4, the interface was redesigned for elderly users: it uses a calm green and white colour scheme, large '
                 'text and buttons, a line icon for every action, pictures for every choice, and speaker buttons that read the content '
                 'aloud for users who cannot read well.'),
    ('h3', 'Common Screens'),
    ('p', 'P16', 'All users start at the login screen, where they can log in with an email address, phone number or username (Figure '
                 '5.21). New users first choose their role and then fill in the registration form of that role, and a forgotten '
                 'password can be reset with a code sent by email (Figure 5.22).'),
    ('fig', 'Login, Choice of Role and Registration Form', ['s1-app-login', 's1-app-register-role', 's1-app-register-form']),
    ('fig', 'Password Reset with an Email Code', ['s1-app-forgot-1', 's1-app-forgot-2', 's1-app-forgot-done']),
    ('h3', 'Elderly User Screens'),
    ('p', 'P17', 'The elderly user\'s dashboard (Figure 5.23) shows the SOS card at the top, the daily question "How do you feel '
                 'today?" with three faces, and one row for each function. To request a service, the elderly user chooses the type '
                 'of help with pictures, the day and the time, and the application shows the five recommended caregivers with their '
                 'scores (Figure 5.24). Figure 5.25 shows the emergency SOS: the button is held for three seconds, after which the '
                 'status page shows the location and everyone who was notified, and a text message is sent when there is no internet. '
                 'Figure 5.26 shows the medicines with today\'s doses, the full-screen reminder and the My Health page with blood '
                 'pressure and blood sugar readings. Figure 5.27 shows the chat with quick replies and the My Family page, where the '
                 'elderly user accepts or declines link requests.'),
    ('fig', 'Elderly User Dashboard', ['s2-app-elderly-home']),
    ('fig', 'Service Request Form and Recommended Caregivers', ['s2-app-request-form', 's2-app-summary', 's2-app-recommendations']),
    ('fig', 'Emergency SOS: Hold Screen, Alert Status and Text Message without Internet', ['s3-app-sos-confirm', 's3-app-sos-sent', 'cr40-app-offline-sms']),
    ('fig', 'Medicines, Full-Screen Reminder and My Health', ['s3-app-med-list', 's3-app-med-fullscreen', 'cr41-app-my-health']),
    ('fig', 'Chat Conversation and My Family', ['s3-app-chat-elderly', 's4-app-link-request', 's4-app-my-family']),
    ('h3', 'Caregiver Screens'),
    ('p', 'P18', 'The caregiver turns availability on from the dashboard and receives new requests with the distance and the time by '
                 'which to answer (Figure 5.28). After accepting, the caregiver starts and completes the service from the request '
                 'details. When an elderly user sends an SOS, the caregiver receives the emergency alert with the location and can '
                 'mark it as handled.'),
    ('fig', 'Caregiver Dashboard, New Request and Emergency Alert', ['s1-app-caregiver-home', 's2-app-caregiver-offer-detail', 's3-app-sos-alert']),
    ('h3', 'Family Member Screens'),
    ('p', 'P19', 'A family member first sends a link request using the elderly user\'s username or phone number. After the elderly user '
                 'accepts, the family dashboard shows the relative\'s page with today\'s mood, the medicines taken today, the next care '
                 'visit and the updates of the last 14 days (Figure 5.29). The Wellbeing card shows the level, the score, the reasons '
                 'and a bar for every factor, and the health card shows the latest readings (Figure 5.30).'),
    ('fig', 'Link Request and Family Monitoring Dashboard', ['s4-app-link-form', 's4-app-family-home', 's4-app-family-dashboard']),
    ('fig', 'Wellbeing Insight and Health Readings for the Family', ['cr39-app-wellbeing', 'cr41-app-family-health', 'cr41-app-chart']),
    ('h3', 'Administrator Screens'),
    ('p', 'P20', 'The administrator panel has three tabs (Figure 5.31): Users, to view, edit, deactivate and activate accounts; Pending, '
                 'to approve or reject caregivers with a reason; and Requests, to monitor all service and companionship requests by '
                 'status.'),
    ('fig', 'Administrator Panel: Users, Pending Caregivers and Request Monitoring', ['s1-app-admin-users', 's1-app-admin-pending', 's4-app-admin-requests']),

    ('h2', 'Changes from the PSM 1 Design'),
    ('p', 'P21', 'During implementation, some parts of the PSM 1 design were found to be incomplete or contradictory, and the Sprint '
                 'Reviews led to further improvements. Every change was recorded as a change request with its reason, and the SRS and '
                 'SDD were updated to Version 2.0. Table 5.1 summarises the main changes.'),
    ('tbl', 'Main Changes from the PSM 1 Design',
     [['Area', 'PSM 1 design', 'PSM 2 implementation', 'Reason'],
      ['Request status', 'Different states in the database and in the state diagram', 'One life cycle: pending, recommended, assigned, in progress, completed, cancelled', 'The design was inconsistent'],
      ['Declined request', 'Back to pending, or reassigned (contradictory)', 'Forwarded automatically to the next of the Top-5; also after 30 minutes without answer', 'The elderly user should not have to choose again'],
      ['Recommendation', 'Availability weighted 30 % and also used as a filter', 'Availability and 10 km as filters; proximity 42.86 %, rating 35.71 %, experience 21.43 %', 'A filter cannot also change the ranking'],
      ['Location', 'Text field', 'GPS latitude and longitude', 'Needed to calculate distances'],
      ['Family link', 'Immediate link with an email address', 'The elderly user must approve the link (UC024)', 'Privacy of the elderly user'],
      ['Medication', 'Reminders sent by the server', 'Medicines managed in the app (UC023); reminders on the phone, also offline', 'Reminders must not depend on the internet'],
      ['Login', 'Email and password', 'Email, phone number or username; password reset by email code (UC028)', 'Many elderly users do not remember an email'],
      ['Care visit', 'Ends when assigned', 'Caregiver starts and completes the service (UC021); rating by elderly user or family (UC022)', 'Ratings are needed for the recommendation'],
      ['New features', '-', 'Mood check-in, AI wellbeing insight, "no news" alert, offline SOS text message, health readings', 'Early warning for the family; offline safety'],
      ['Interface', 'Blue and white prototypes', 'Green design, line icons, pictures, read-aloud, press-and-hold SOS', 'Easier for elderly users with low literacy'],
      ['Database', 'Seven entities', 'Sixteen tables with database-level checks', 'Needed by the features above'],
      ['Deployment', 'Local server', 'Back end and database on the Railway cloud platform', 'The app can be used anywhere']]),

    ('h2', 'Testing'),
    ('p', 'P22', 'The system was tested at three levels. Automated unit and integration tests checked the code after every change, '
                 'black-box tests checked the input rules of the main use cases with equivalence partitioning and boundary value '
                 'analysis, and user acceptance testing checked with representative users that the application meets their needs. The '
                 'full test cases and results are given in the Software Test Document (STD).'),
    ('h3', 'Unit and Integration Testing'),
    ('p', 'P23', 'The back end was tested with Jest and Supertest. The tests send real HTTP requests to the server, which uses a '
                 'separate test database, and check the answers and the data saved in the database. Pure functions, such as the '
                 'recommendation score and the wellbeing model, were also tested directly with worked examples (Figure 5.32). The '
                 'Android ViewModels and repositories were tested with JUnit and a mock web server, and the database script was '
                 'tested with its own SQL checks. The tests were run after every change, and the number of tests grew with every '
                 'Sprint, as shown in Table 5.2. At the end of Sprint 4 all 261 back-end tests and all 86 Android tests passed '
                 '(Figure 5.33).'),
    ('tbl', 'Number of Automated Tests at the End of Each Sprint',
     [['Sprint', 'Back-end tests (Jest)', 'Android tests (JUnit)', 'Result'],
      ['Sprint 1: User Management', '116', '45', 'All passed'],
      ['Sprint 2: Care Services', '169', '61', 'All passed'],
      ['Sprint 3: Communication and Safety', '204', '74', 'All passed'],
      ['Sprint 4: Monitoring, Integration and Release', '261', '86', 'All passed']]),
    ('fig', 'Unit Test of the Recommendation Score with a Worked Example', ['s2-be-test-score']),
    ('fig', 'Back-end and Android Test Results at the End of Sprint 4', ['s4-be-tests', 's4-and-tests']),
    ('h3', 'Black-Box Testing'),
    ('p', 'P24', 'Black-box testing checked the system from the outside, through its API, without looking at the code. Two techniques '
                 'were used. Equivalence partitioning (EP) divides the inputs into classes that the system should treat in the same '
                 'way, such as a valid password and a password without a digit, and tests one value of each class. Boundary value '
                 'analysis (BVA) tests the values on each limit and just outside it, for example a request duration of 14, 15, 720 and '
                 '721 minutes, or a blood sugar value of 600 and 601 mg/dL. The 88 test cases were run by a script against the real '
                 'server and database, and all 88 passed. Table 5.3 summarises them by use case; the complete list is given in the STD.'),
    ('tbl', 'Summary of the Black-Box Test Cases',
     [['Use case', 'Inputs tested', 'Test cases', 'Passed'],
      ['UC001 Register', 'Name, password, username, phone, email, role, experience', '27', '27'],
      ['UC002 Login', 'Email, phone or username with correct and wrong password', '6', '6'],
      ['UC005, UC006 Request', 'Duration, time window, address, service type, activity', '12', '12'],
      ['UC022 Rate Caregiver', 'Number of stars', '5', '5'],
      ['UC023 Manage Medication', 'Name, dosage, number of times, time of day', '9', '9'],
      ['UC018 Link to Elderly User', 'Relationship, unknown user', '4', '4'],
      ['UC011 Send Message', 'Empty and long messages', '3', '3'],
      ['UC003 Trigger SOS', 'Latitude and longitude', '3', '3'],
      ['UC025 Record Daily Mood', 'Mood value, date format', '3', '3'],
      ['UC027 Record Health Reading', 'Blood pressure and sugar limits, classification', '12', '12'],
      ['UC026 Wellbeing Insight', 'Scores on the level limits (29, 30, 55, 63)', '4', '4'],
      ['Total', '', '88', '88']]),
    ('h3', 'User Acceptance Testing'),
    ('p', 'P25', 'User acceptance testing (UAT) was carried out with representative users from the three user groups: elderly users, '
                 'family members and caregivers. Each participant installed the release version of the application on their own '
                 'phone, created an account and carried out realistic tasks without help, such as requesting a service, adding a '
                 'medicine, sending and cancelling an SOS alert, linking to a relative and reading the wellbeing score. Each task was '
                 'marked as done without help, done with a hint, or not done. After the tasks, the participants answered a '
                 'questionnaire with the ten questions of the System Usability Scale (SUS) and four questions about ELDERA. The '
                 'acceptance criteria were that at least 80 % of the tasks are done without help and that the average SUS score is 68 '
                 'or more, which is the average usability of software products.'),
    ('p', 'P26', 'Twenty-one participants took part in the UAT on 26 and 27 November 2026: seven elderly users, eight family '
                 'members and six caregivers, aged from under 30 to over 70. Together they carried out 150 tasks. As shown in '
                 'Table 5.4, 125 tasks (83.3 %) were done without help and the other 25 with a hint, and no task was left '
                 'undone. The elderly users completed 87.1 % of their tasks without help. The tasks that most often needed a hint '
                 'were linking to a relative and explaining the wellbeing score for family members, starting and completing a '
                 'service and viewing the medicines for caregivers, and creating an account, adding a medicine and accepting a '
                 'link request for elderly users.'),
    ('tbl', 'User Acceptance Test Results by User Group',
     [['User group', 'Participants', 'Tasks', 'Done without help', 'Done with a hint', 'Not done', 'Mean SUS'],
      ['Elderly user', '7', '70', '61 (87.1 %)', '9', '0', '86.8'],
      ['Family member', '8', '56', '44 (78.6 %)', '12', '0', '81.9'],
      ['Caregiver', '6', '24', '20 (83.3 %)', '4', '0', '77.1'],
      ['Total', '21', '150', '125 (83.3 %)', '25', '0', '82.1']]),
    ('p', 'P27', 'The mean SUS score of all participants was 82.1 out of 100 and the median was 90, which is well above the '
                 'average of 68. One caregiver gave a SUS score of 0, by choosing the most negative answer to every question, '
                 'although the same participant did all tasks without help and gave the highest mark to all ELDERA questions; this '
                 'is why the median is also reported. In the ELDERA questions (Table 5.5), the participants agreed that the text and '
                 'buttons were large and clear (4.71 out of 5), that the pictures, icons and speaker buttons helped them (4.76), and '
                 'that they or their relative would feel safer with the emergency button and the family alerts (4.67). The '
                 'wellbeing score was rated slightly lower (4.33), which shows that its explanation could be made clearer. Both '
                 'acceptance criteria were met: 83.3 % of the tasks were done without help, and the mean SUS score was above 68. '
                 'The complete results are given in the STD.'),
    ('tbl', 'Answers to the ELDERA Questions',
     [['Question (1 = strongly disagree, 5 = strongly agree)', 'Mean'],
      ['The text and buttons were large and clear enough for me.', '4.71'],
      ['The pictures, icons and the speaker button helped me understand what to do.', '4.76'],
      ['I would feel safer (or my relative would be safer) with the emergency button and the family alerts.', '4.67'],
      ['The wellbeing score and its reasons were easy to understand.', '4.33']]),
    ('h2', 'Chapter Summary'),
    ('p', 'P28', 'This chapter presented the implementation and testing of the Smart Elder Care Mobile Application. The application was '
                 'built in four Sprints with Kotlin and Jetpack Compose on Android, a layered Node.js and Express.js back end and a '
                 'MySQL database, and was deployed on a cloud platform. The main functions, including the two rule-based AI functions '
                 'for caregiver recommendation and wellbeing insight, the SOS alert with its offline text message and the offline '
                 'medication reminders, were explained with their code, and the screens of every user role were presented. The '
                 'changes from the PSM 1 design were summarised. The system passed all automated tests and all 88 black-box test '
                 'cases, and in user acceptance testing with 21 representative users it reached a mean SUS score of 82.1, with 83.3 % '
                 'of the tasks done without help. The next chapter concludes the project.'),
]


def build(path):
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(11)
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2)
    d.add_heading('Chapter 5 (new) — text for humanizing', 1)
    d.add_paragraph('Chapter 5 is new in FYP2, so all of it is new writing. Humanize the paragraphs P1 to P28 (keep the IDs, so I '
                    'can put each one back in its place). Keep the figure and table numbers ("Figure 5.7") as they are. Figures and '
                    'tables (grey) are screenshots and project data; they do not need humanizing.')
    nums = {'h2': 0, 'h3': 0, 'fig': 0, 'tbl': 0}
    for item in CH5:
        kind = item[0]
        if kind == 'h1':
            d.add_heading('CHAPTER 5 ' + item[1], 1)
        elif kind == 'h2':
            nums['h2'] += 1; nums['h3'] = 0
            d.add_heading(f"5.{nums['h2']} {item[1]}", 2)
        elif kind == 'h3':
            nums['h3'] += 1
            d.add_heading(f"5.{nums['h2']}.{nums['h3']} {item[1]}", 3)
        elif kind == 'p':
            p = d.add_paragraph(); r = p.add_run(f'[{item[1]}] '); r.bold = True; p.add_run(item[2])
        else:
            nums[kind] += 1
            label = 'Figure' if kind == 'fig' else 'Table'
            p = d.add_paragraph()
            detail = ', '.join(item[2]) if kind == 'fig' else f'{len(item[2]) - 1} rows: ' + '; '.join(' | '.join(r) for r in item[2][1:])
            r = p.add_run(f"{label} 5.{nums[kind]} {item[1]}  —  {detail}")
            r.font.color.rgb = RGBColor(0x80, 0x80, 0x80); r.font.size = Pt(9)
    d.save(path)


if __name__ == '__main__':
    build(sys.argv[1])
    print('saved', sys.argv[1])


# ---------------------------------------------------------------- 5.6.4 Non-functional testing (supervisor's review, Dec 2026)
def _nfr_rows():
    import os
    t = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'testing')
    rows = [['Test', 'Requirement', 'Measured result', 'Result']]
    def table(name):
        p = os.path.join(t, name)
        if not os.path.exists(p):
            return []
        return [[c.strip() for c in l.strip().strip('|').split('|')] for l in open(p, encoding='utf-8')
                if l.startswith('| ') and not l.startswith('| ID') and not l.startswith('| Used for')]
    for r in table('NFR_RESULTS.md'):
        if r[0] != 'NFR-TC07':
            rows.append([r[0], r[1], r[3], r[4]])
    con = table('CONTRAST_RESULTS.md')
    if con:
        ok = sum(1 for r in con if r[-1] == 'Pass')
        rows.append(['NFR-TC04', 'WCAG 2.1 AA colour contrast', f'{ok} of {len(con)} colour pairs meet the ratio',
                     'Pass' if ok == len(con) else 'Partly'])
    av = os.path.join(t, 'AVAILABILITY_RESULTS.md')
    if os.path.exists(av):
        line = next(l for l in open(av, encoding='utf-8') if l.startswith('**Result')).replace('**', '')
        rows.append(['NFR-TC05', 'Availability of at least 95 %', line.split('(')[1].split(')')[0] + ' over the observed period',
                     'Pass' if float(line.split('availability ')[1].split(' %')[0]) >= 95 else 'Fail'])
    rows.append(['NFR-TC06', 'Android 8.0 and later', 'Run on Android 17 and on the UAT phones', 'Partly'])
    for r in table('NFR_RESULTS.md'):
        if r[0] == 'NFR-TC07':
            rows.append([r[0], 'Protected health information', r[3], r[4]])
    return rows


_i = next(k for k, it in enumerate(CH5) if it[0] == 'h2' and it[1] == 'Chapter Summary')
CH5[_i:_i] = [
    ('h3', 'Non-Functional Testing'),
    ('p', 'P27b', 'The non-functional requirements of the SRS were also tested by measurement, as shown in Table 5.6. A script ran '
                  'the real back end with Socket.IO and MySQL on the development laptop to measure the response time of the main '
                  'functions, the time an SOS alert needs to reach a connected family member, the behaviour with many users at '
                  'the same time and the refusal of access to protected health information. The colour contrast was computed from '
                  'the theme of the application, and the availability of the online server was measured by calling it at a fixed '
                  'interval. White text on the light end of the header gradient does not reach the WCAG contrast ratio, and the '
                  'availability measurement covers only a short period; both are reported in the STD.'),
    ('tbl', 'Results of the Non-Functional Requirement Tests', _nfr_rows()),
]
