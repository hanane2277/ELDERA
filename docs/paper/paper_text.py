# Text of the FYP2 short paper (IEEE conference style, 8 pages). Built on the template by build_paper.py.
TITLE = 'Design and Implementation of a Smart Elder Care Mobile Application with Rule-Based AI Caregiver Recommendation and Wellbeing Insight'
AUTHOR = 'Hanane Mohsen Molla Mirzaie, Sasan Sarbast'
RUNNING_HEAD = 'H. M. Molla Mirzaie and S. Sarbast / IJIC (2026)'
FIRST_HEAD = 'International Journal of Innovative Computing (2026)'
AFFILIATION = ['Dept. of Software Engineering', 'Qaiwan International University', 'Sulaymaniyah, Iraq']

ABSTRACT = ('Older adults who live alone or with little family support face daily risks: an emergency may not be reported in time, '
            'medicines are forgotten, suitable caregivers are hard to find, and families who live far away notice problems late. '
            'Existing applications usually cover only one of these needs and are difficult for older users to operate. This paper '
            'presents ELDERA, the Smart Elder Care Mobile Application, a native Android application that links elderly users, '
            'family members, caregivers and administrators in one system. It provides service and companionship requests, a '
            'rule-based AI caregiver recommendation, a press-and-hold SOS alert that falls back to a text message without internet, '
            'offline medication reminders, real-time chat and notifications, a family monitoring dashboard, a daily mood check-in, '
            'blood pressure and blood sugar readings, and an explainable rule-based wellbeing score that warns the family early. The '
            'system was developed with Scrum in four Sprints using Kotlin and Jetpack Compose, Node.js with Express.js and MySQL, and '
            'was deployed on a cloud platform. It passed 261 automated back-end tests, 86 Android tests and 88 black-box test cases. '
            'In user acceptance testing with 21 elderly users, family members and caregivers, 83.3 % of the tasks were completed '
            'without help and the mean System Usability Scale score was 82.1.')
KEYWORDS = 'elderly care, mobile application, rule-based artificial intelligence, caregiver recommendation, wellbeing monitoring, usability'

BODY = [
    ('h1', 'Introduction'),
    ('p', 'The world population is ageing quickly. The number of people aged 65 and over is expected to more than double by 2050 '
          '[1], and many older adults live alone or far from their children. The World Health Organization notes that older '
          'adults face daily challenges with medication, access to care and emergency response, which can become serious when no '
          'help is available [2]. Social isolation and loneliness are also common and affect both mental and physical health '
          '[3], [4].'),
    ('p', 'Mobile technology can help, but most existing elderly care applications focus on one function, such as medication '
          'tracking or companionship, so families must combine several applications. These applications are also rarely designed '
          'for users with poor eyesight, little digital experience or low literacy [5]. Five problems were therefore identified '
          'for this project: an incident such as a fall may not be reported in time, especially without internet; medicines are '
          'forgotten without the family knowing; reliable caregivers who match the older person\'s needs and area are hard to '
          'find; families who live far away notice changes in health only late; and current applications are difficult for '
          'many older people to use.'),
    ('p', 'The aim of the project was to develop a single, easy-to-use mobile application that links elderly users, caregivers '
          'and families. Its objectives were to elicit requirements from representative stakeholders, to design the system with '
          'clearly defined modules, to develop it with integrated care services and a rule-based AI caregiver recommendation, and '
          'to test and evaluate its usability and effectiveness. The main contributions of this paper are: (i) an integrated '
          'elderly care application for four user roles; (ii) two explainable rule-based AI functions, one that recommends '
          'caregivers and one that turns everyday information into an early warning for the family; (iii) offline safety '
          'features for emergencies and medicines; and (iv) an evaluation with automated, black-box and user acceptance testing.'),

    ('h1', 'Literature Review'),
    ('h2', 'Existing Systems'),
    ('p', 'Four existing applications were reviewed. Honor connects families with trained home caregivers [6], and Papa offers '
          'companionship and help with daily tasks [7]. CareZone [8] and MyTherapy [9] focus on medication lists and reminders. '
          'Table I compares them with the proposed system. None of them combines emergency alerts, caregiver matching, '
          'medication management and family monitoring, and none provides an AI recommendation, an early warning for the family '
          'or an emergency alert without internet. Information and communication technology has been shown to reduce social '
          'isolation among older adults [10], which supports including chat and companionship in the same application.'),
    ('p', 'Design guidelines for older adults recommend large touch targets, high contrast, simple and consistent navigation, '
          'and redundant cues such as icons and sound, because ageing brings changes in vision, hearing, memory and motor control '
          '[5]. Many older people also have little experience with smartphones and some cannot read well, so a feature that needs '
          'many steps or much reading is often not used at all. These guidelines shaped the interface of ELDERA as much as the '
          'feature list did.'),
    ('tbl', 'Comparison of Existing Systems with the Proposed System',
     [['Feature', 'CareZone', 'MyTherapy', 'Papa', 'Honor', 'ELDERA'],
      ['Medication reminder', 'Yes', 'Yes', 'No', 'No', 'Yes'],
      ['Emergency SOS alert', 'No', 'No', 'No', 'No', 'Yes'],
      ['Caregiver matching', 'No', 'No', 'No', 'Yes', 'Yes'],
      ['AI recommendation', 'No', 'No', 'No', 'No', 'Yes'],
      ['Family monitoring', 'No', 'No', 'No', 'Partial', 'Yes'],
      ['Companionship', 'No', 'No', 'Yes', 'No', 'Yes'],
      ['Real-time chat', 'No', 'No', 'No', 'Partial', 'Yes'],
      ['Health readings', 'Yes', 'Yes', 'No', 'No', 'Yes'],
      ['Wellbeing early warning', 'No', 'No', 'No', 'No', 'Yes'],
      ['SOS without internet', 'No', 'No', 'No', 'No', 'Yes'],
      ['Read-aloud, pictures', 'No', 'No', 'No', 'No', 'Yes']]),
    ('h2', 'Rule-Based AI and Technologies'),
    ('p', 'Machine learning needs a large amount of historical data, which a new system does not have, and its decisions are '
          'difficult to explain. A rule-based approach applies predefined, weighted criteria, so every result can be traced to '
          'its causes; this transparency is important in elderly care, where families must trust an alert [11]. A rule-based '
          'model can also be started on the first day, can be tested with exact expected values, and can be changed by '
          'adjusting a weight rather than by retraining. Its weakness is that the rules do not adapt to individual users by '
          'themselves, so the weights must be chosen carefully from the requirements; in ELDERA they come from the survey '
          'priorities and the PSM 1 design. Both AI functions of ELDERA are therefore rule-based. The application follows a client-server architecture with a RESTful '
          'API [12] secured by JSON Web Tokens [13]; passwords are stored as bcrypt hashes [14]. Socket.IO keeps an open '
          'connection for instant chat and notifications [15], and Firebase Cloud Messaging delivers push notifications when '
          'the application is closed [16]. The Android interface was built with Jetpack Compose [17].'),

    ('h1', 'Methodology'),
    ('p', 'Scrum was chosen because it supports iterative and incremental development, regular feedback and changing '
          'requirements [18], [19]. In PSM 1 (Sprint 0) the requirements were collected and the system was designed. A structured '
          'online survey of 30 elderly people, family members and caregivers, with closed and Likert-scale questions, asked about '
          'daily challenges, the use of digital care applications and the wanted features. The main results are given in Table '
          'II. Emergency response and medication management were the most pressing challenges, and medication reminders and SOS '
          'alerts the most wanted features. Of the respondents, 41.4 % had used an elderly care application before, but 59.1 % of '
          'those who rated it gave 2 or less out of 5; 76.6 % rated simplicity as very important and 62.1 % were concerned about '
          'the privacy of their data. These results set the priority of the modules and made ease of use and privacy design '
          'requirements.'),
    ('tbl', 'Main Survey Results (n = 30)',
     [['Item', 'Type', 'Share'],
      ['Emergency response', 'Challenge', '79.3 %'],
      ['Medication management', 'Challenge', '72.4 %'],
      ['Transportation help', 'Challenge', '65.5 %'],
      ['Finding a good caregiver', 'Challenge', '62.1 %'],
      ['Loneliness and isolation', 'Challenge', '58.6 %'],
      ['Medication reminders', 'Feature', '96.6 %'],
      ['Emergency SOS alerts', 'Feature', '89.7 %'],
      ['AI caregiver recommendation', 'Feature', '58.6 %'],
      ['Service or companionship requests', 'Feature', '55.2 %'],
      ['Family monitoring', 'Feature', '55.2 %']]),
    ('p', 'In PSM 2 the application was built in four development Sprints (Table III). Each Sprint delivered a tested increment '
          'that was tried on an Android device in a Sprint Review. Design changes found during the Sprints, for example '
          'contradictions in the PSM 1 design, were recorded as change requests, and the requirements and design documents were '
          'updated to Version 2.0.'),
    ('p', 'Every Sprint followed the same routine. The Sprint Backlog was taken from the user stories of the Product Backlog, '
          'the database, back-end and Android parts of each feature were built and tested together, and the increment was '
          'reviewed with a step-by-step test guide on the emulator and on a phone. Automated tests were written with the code, '
          'so that the whole test suite could be run again after every change. The source code and the documents were kept in a '
          'Git repository, and every finished piece of work was saved as a commit, which made the progress of each Sprint '
          'traceable.'),
    ('tbl', 'Development Sprints of PSM 2',
     [['Sprint', 'Increment'],
      ['1. User management', 'Registration, login by email, phone or username, password reset, roles, profiles, caregiver approval'],
      ['2. Care services', 'Service and companionship requests, AI recommendation, automatic forwarding, service progress, rating'],
      ['3. Communication and safety', 'Chat, notifications, SOS alert, medication management and offline reminders'],
      ['4. Monitoring and release', 'Family linking and dashboard, request monitoring, mood check-in, wellbeing insight, offline SOS text message, health readings, cloud deployment, testing']]),

    ('h1', 'Requirements and Design'),
    ('h2', 'Users and Use Cases'),
    ('p', 'The system has four actors. Elderly users request services and companionship, send SOS alerts, manage medicines, '
          'record their mood and health readings, chat and approve family links. Caregivers set their availability, accept or '
          'decline requests and record the progress of a service. Family members link to an elderly relative, monitor the '
          'dashboard and the wellbeing score, receive alerts and rate caregivers. Administrators manage users, approve '
          'caregivers and monitor requests. The final design has 28 use cases (Fig. 1), eight of which were added during PSM 2.'),
    ('fig', 'Use case diagram of ELDERA.', ['diagrams:use_case_diagram'], 'column'),
    ('h2', 'Architecture'),
    ('p', 'ELDERA uses a three-tier client-server architecture (Fig. 2). The presentation tier is the Android application, '
          'built with Kotlin and Jetpack Compose using the Model-View-ViewModel pattern with a repository for each feature. The '
          'business logic tier is a Node.js and Express.js server organised in layers: each request passes a route, input '
          'validation, an authentication and role check, a service with the business rules and a repository with parameterised '
          'SQL. The server also runs the two AI functions and scheduled jobs. The data tier is a MySQL database with sixteen '
          'tables, whose integrity is also enforced by keys and check constraints. External services provide push '
          'notifications, email for password reset codes and the mobile network for emergency text messages. The server and '
          'database were deployed on the Railway cloud platform, so the application can be used anywhere.'),
    ('fig', 'Three-tier architecture of ELDERA.', ['diagrams:sdd_architecture'], 'column'),
    ('h2', 'Non-Functional Requirements'),
    ('p', 'Usability was the most important quality: every main function must be reachable within three taps from the home '
          'screen, every action is shown with an icon and a picture, the elderly user\'s screens can be read aloud, and text '
          'colours meet the WCAG 2.1 AA contrast ratio. For performance, the system must respond within three seconds under '
          'normal network conditions, an SOS alert must reach the helpers within five seconds, and reminders must ring at the '
          'scheduled minute. For security, all requests are authenticated with JSON Web Tokens, access is checked by role, and '
          'personal and health data are visible to a family member only after the elderly user has approved the link. The '
          'application supports Android 8.0 and later.'),
    ('h2', 'Database Design'),
    ('p', 'The PSM 1 design had seven entities. During implementation the database grew to sixteen tables (Fig. 3). All '
          'accounts are kept in one users table with a role, and role-specific fields are checked by constraints. The '
          'medication reminder became three tables: the medicine, its daily times and a log of every dose as taken or missed. '
          'Family links became a separate table with the elderly user\'s approval, and new tables store ratings, device tokens, '
          'password reset codes, mood answers, health readings and the wellbeing alerts already sent, so that a family is not '
          'alerted twice on the same day.'),
    ('fig', 'Entity relationship diagram of the implemented database.', ['diagrams:sdd_erd'], 'column'),

    ('h1', 'Rule-Based AI Components'),
    ('h2', 'Caregiver Recommendation'),
    ('p', 'When an elderly user requests a service or companionship, the recommendation engine works in four steps. First, hard '
          'rules keep only approved, active and available caregivers who are not busy at the requested time. The distance '
          'between each caregiver and the place of the service is calculated from GPS positions with the Haversine formula, and '
          'only caregivers within 10 km remain. Second, each caregiver receives a score from 0 to 100 from three normalised '
          'criteria (Table IV). The PSM 1 design weighted availability, proximity, rating and experience 30, 30, 25 and 15; '
          'because availability became a filter, the other three weights were re-normalised. Third, caregivers are ranked by '
          'score, with ties broken by rating and then distance. Finally, the top five are shown with their scores and stored with '
          'the request. For example, a caregiver 2 km away with 4.5 stars and 8 years of experience scores 75.'),
    ('tbl', 'Criteria of the Caregiver Recommendation',
     [['Criterion', 'Weight', 'Normalised value (0-1)'],
      ['Proximity', '42.86 %', '1 - distance / 10 km'],
      ['Rating', '35.71 %', 'average stars / 5 (no ratings: 3 / 5)'],
      ['Experience', '21.43 %', 'min(years, 20) / 20']]),
    ('p', 'Storing the ranked list allows automatic forwarding: if the selected caregiver declines, or does not answer within '
          '30 minutes, the request is offered to the next caregiver in the list and the elderly user is informed. The elderly '
          'user therefore never has to repeat the selection. After a completed service, the elderly user or a family member can '
          'rate the caregiver, and the rating feeds back into future recommendations.'),
    ('h2', 'Wellbeing Insight'),
    ('p', 'The second AI function looks at everyday information together, as a careful relative would, and warns the family when '
          'the pattern is worrying even if the elderly user never presses SOS. Five factors are turned into values between 0 and '
          '1 and multiplied by their weights (Table V); the sum is a risk score from 0 to 100. A score below 30 is Low, 30 to 59 '
          'Medium and 60 or more High. Because every point comes from one factor, the model writes a plain sentence for each '
          'factor that adds points, such as "Said Not well on 2 of the last 3 days" or "Missed 3 of 9 medicine doses", which the '
          'family sees with the score.'),
    ('tbl', 'Factors of the Wellbeing Score',
     [['Factor', 'Weight', 'Value (0-1)'],
      ['Mood', '30', '"Not well" days in the last 3 days (an "Okay" day counts 0.3)'],
      ['Medicines', '25', 'share of doses missed in the last 3 days'],
      ['SOS alerts', '15', 'alerts in the last 7 days, out of 2'],
      ['Application use', '15', '0 below 24 h without use, 0.5 up to 48 h, 1 above'],
      ['Health readings', '15', 'share of readings out of range in the last 3 days']]),
    ('p', 'Fig. 4 shows the activity of the wellbeing insight, from collecting the signals of the elderly user to the alerts '
          'that reach the family.'),
    ('fig', 'Activity diagram of the wellbeing insight.', ['diagrams:uc026_ad'], 'column'),
    ('p', 'A scheduled job calculates the score for every elderly user every 15 minutes. When the level is Medium or High, the '
          'approved family members receive an alert with the reasons, at most once a day and again only if the level rises to '
          'High. The same job sends a "no news" alert when an elderly user has neither opened the application nor answered the '
          'daily mood question by 12:00. Missing information, such as having no health readings, adds no points, so the model '
          'does not raise alarms about data it does not have.'),
    ('p', 'For example, an elderly user who answered "Not well" on each of the last three days receives 30 points from the mood '
          'factor, which is exactly the Medium limit. If the same user also missed every medicine dose in those days, 25 points '
          'are added and the score is 55, still Medium. If the user then does not open the application for 30 hours, the '
          'activity factor adds 7.5 points and the score of 63 becomes High, so the family receives a second alert on the same '
          'day with three reasons. These cases on the level limits were also used as black-box test cases.'),

    ('h1', 'Implementation'),
    ('p', 'Table VI lists the main technologies and versions used. The Android application targets Android 17 (API level 37) '
          'and supports devices from Android 8.0, and the back end and database run on the Railway cloud platform.'),
    ('tbl', 'Technologies Used',
     [['Layer', 'Technology'],
      ['Android client', 'Kotlin 2.4, Jetpack Compose, MVVM, Retrofit'],
      ['Back end', 'Node.js 24 LTS, Express 5'],
      ['Database', 'MySQL 8.4 LTS (Docker in development)'],
      ['Real time', 'Socket.IO 4, Firebase Cloud Messaging'],
      ['Security', 'JSON Web Tokens, bcrypt, input validation'],
      ['Testing', 'Jest, Supertest, JUnit, mock web server'],
      ['Deployment', 'Railway cloud platform, signed Android APK']]),
    ('p', 'The interface was designed for older users: a calm green and white theme, large text and buttons, a line icon for '
          'every action, pictures for every choice, and speaker buttons that read the content aloud for users who cannot read '
          'well. The elderly user\'s dashboard shows the SOS card, the question "How do you feel today?" with three faces, and one '
          'row per function (Fig. 6). To avoid false alarms, the SOS button must be held for three seconds. The alert, with the '
          'GPS location, is sent to the assigned caregivers, available caregivers within 10 km and all approved family members. '
          'If the phone has no internet, the application sends a text message with the elderly user\'s name, address and a map '
          'link directly to the emergency contact.'),
    ('p', 'Fig. 5 shows the SOS sequence. The server first checks whether an alert is already active, so pressing SOS twice '
          'does not notify anyone twice. It then stores the alert with the time and location, selects the receivers and sends '
          'each of them a notification. Helpers can open the alert, see the location on a map, call the elderly user and mark '
          'the alert as handled, which informs the others; the elderly user can also cancel the alert when safe.'),
    ('fig', 'Sequence diagram of the SOS alert.', ['diagrams:uc003_sd'], 'column'),
    ('fig', 'Elderly user screens: dashboard, recommended caregivers and SOS hold screen.',
     ['shots:s2-app-elderly-home', 'shots:s2-app-recommendations', 'shots:s3-app-sos-confirm'], 'row'),
    ('p', 'Medication reminders had to ring at the right minute even without internet, so they are scheduled on the phone with '
          'exact system alarms. A full-screen reminder shows the medicine and reads it aloud; if it is not answered it rings '
          'again after 15 minutes, and a second unanswered reminder records the dose as missed and alerts the family. Answers '
          'are queued on the phone and sent when it is online. Every notification is stored in the database and then delivered '
          'through Socket.IO while the application is open or as a push notification when it is closed, so no alert is lost.'),
    ('p', 'Security was built into every layer. Passwords are stored only as bcrypt hashes and must have at least eight '
          'characters with a letter and a digit; repeated login attempts from one network are limited; and a forgotten password '
          'is reset with a six-digit code that is valid for 15 minutes and stored only as a hash. Every endpoint checks the '
          'user\'s role, so, for example, only administrators can approve caregivers, and a caregiver can see an elderly user\'s '
          'medicines only while serving that person. All input is validated on the server, all database queries are '
          'parameterised, and the online server is reached only over HTTPS.'),
    ('p', 'Family members link to an elderly relative only after the relative approves the request. The family dashboard (Fig. '
          '7) shows today\'s mood, the medicines taken, the next care visit, the updates of the last 14 days, the wellbeing card '
          'with a bar for each factor, and the latest blood pressure and blood sugar readings with a 30-day chart.'),
    ('fig', 'Family member screens: relative\'s page, wellbeing card and health readings.',
     ['shots:s4-app-family-dashboard', 'shots:cr39-app-wellbeing', 'shots:cr41-app-chart'], 'row'),
    ('p', 'Caregivers turn their availability on from the dashboard and receive new requests with the distance and the time '
          'by which to answer (Fig. 8). After accepting a request they can see the elderly user\'s phone number and medicines, '
          'and they record the start and the end of the visit, which allows the elderly user or family to rate them. The '
          'administrator panel has three tabs: Users, to view, edit, deactivate and activate accounts; Pending, to approve or '
          'reject caregivers with a reason that is sent to them; and Requests, to monitor all requests by status.'),
    ('fig', 'Caregiver dashboard, new request details and the administrator\'s pending caregivers.',
     ['shots:s1-app-caregiver-home', 'shots:s2-app-caregiver-offer-detail', 'shots:s1-app-admin-pending'], 'row'),

    ('h1', 'Testing and Results'),
    ('h2', 'Automated and Black-Box Testing'),
    ('p', 'The back end was tested with Jest and Supertest, which send real HTTP requests to the server running on a separate '
          'test database; the pure AI functions were also tested with worked examples. The Android ViewModels and repositories '
          'were tested with JUnit and a mock web server. The tests were run after every change, and at the end of Sprint 4 all '
          '261 back-end tests and all 86 Android tests passed. Black-box testing used equivalence partitioning and boundary value '
          'analysis on the inputs of the main use cases, for example request durations of 14, 15, 720 and 721 minutes, ratings of '
          '0 to 6 stars, and wellbeing scores of 29, 30, 55 and 63 on the level limits. All 88 black-box test cases passed when '
          'run by a script against the real server and database (Table VII).'),
    ('tbl', 'Summary of Testing',
     [['Test level', 'Tests', 'Passed'],
      ['Back-end unit and integration (Jest)', '261', '261'],
      ['Android unit (JUnit)', '86', '86'],
      ['Black-box (EP and BVA)', '88', '88']]),
    ('h2', 'User Acceptance Testing'),
    ('p', 'User acceptance testing (UAT) was carried out with 21 participants: 7 elderly users, 8 family members and 6 '
          'caregivers, aged from under 30 to over 70. The release version of the application was installed on an Android phone, '
          'and each participant created an account and carried out realistic tasks for their role without help, such as '
          'requesting a service, adding a medicine, sending and cancelling an SOS alert, linking to a relative and explaining the '
          'wellbeing score. Each task was marked as done without help, done with a hint or not done. The participants then '
          'answered the ten questions of the System Usability Scale (SUS) [20] and four ELDERA questions. The acceptance '
          'criteria were at least 80 % of tasks done without help and a mean SUS score of at least 68, the average usability of '
          'software products [21].'),
    ('tbl', 'User Acceptance Test Results',
     [['Group', 'n', 'Tasks', 'Without help', 'Hint', 'Mean SUS'],
      ['Elderly users', '7', '70', '87.1 %', '9', '86.8'],
      ['Family members', '8', '56', '78.6 %', '12', '81.9'],
      ['Caregivers', '6', '24', '83.3 %', '4', '77.1'],
      ['Total', '21', '150', '83.3 %', '25', '82.1']]),
    ('p', 'Of the 150 tasks, 125 (83.3 %) were done without help, 25 with a hint and none were left undone (Table VIII). The '
          'elderly users, the main target group, completed 87.1 % of their tasks without help; the hints were mostly needed for '
          'creating an account, adding a medicine and accepting a link request. The mean SUS score was 82.1 and the median 90 '
          '(Fig. 9), well above the average of 68. One caregiver gave a score of 0 by choosing the most negative answer to every '
          'question, although the same participant completed every task without help and gave the highest mark to all ELDERA '
          'questions; this response lowers the caregivers\' mean, which is why the median is also reported. In the ELDERA '
          'questions the participants agreed that text and buttons were large and clear (4.71 of 5), that pictures, icons and '
          'speaker buttons helped them (4.76) and that the SOS button and family alerts would make them feel safer (4.67). The '
          'wellbeing score was rated slightly lower (4.33), showing that its explanation can be made clearer. Both acceptance '
          'criteria were met.'),
    ('h2', 'Discussion'),
    ('p', 'The results suggest that the senior-friendly design worked: the elderly users, the group most likely to struggle '
          'with technology, had the highest share of tasks done without help and the highest mean SUS score. Tasks that were '
          'done in one step from the dashboard, such as the mood check-in, the SOS alert and the speaker buttons, were completed '
          'by every elderly participant without help, while tasks that need a form, such as creating an account or adding a '
          'medicine, sometimes needed a hint. Family members needed hints mainly for linking to a relative and explaining the '
          'wellbeing score, which shows that these two flows should be explained better inside the application. The evaluation '
          'has limits: the participants were recruited by the developer, the sessions were short, and long-term use and the '
          'accuracy of the wellbeing alerts in real life could not be measured.'),
    ('fig', 'Mean SUS score by user group (dashed line: average usability, 68).', ['chart:sus'], 'column'),

    ('h1', 'Conclusion and Future Work'),
    ('p', 'This paper presented ELDERA, an Android application that brings service requests, caregiver recommendation, '
          'emergency alerts, medication management, communication and family monitoring for older adults into one system. Two '
          'explainable rule-based AI functions recommend suitable caregivers and give families an early warning based on mood, '
          'medicines, SOS alerts, application use and health readings. Medication reminders and the emergency text message work '
          'without internet. All four project objectives were achieved: the requirements were collected from 30 stakeholders, '
          'the system was designed and implemented in four Scrum Sprints, it passed all automated and black-box tests, and in '
          'user acceptance testing it reached a mean SUS score of 82.1 with 83.3 % of tasks completed without help.'),
    ('p', 'The system has limitations. It runs only on Android and is available in English only; most functions still need '
          'internet; health readings are entered by hand and the limits are for home use, not diagnosis; the AI rules were set '
          'by design rather than learned from data; and the user acceptance testing involved 21 participants over two days. '
          'Future work includes Kurdish and Arabic versions, an iOS version, video calls, payment for care services, fall '
          'detection and connection to medical devices, and, once enough real data is available, a comparison of the rule-based '
          'models with machine learning models.'),
]

REFERENCES = [
    'United Nations, Department of Economic and Social Affairs, Population Division, "World Population Prospects 2022: Summary of results," United Nations, New York, 2022.',
    'World Health Organization, "Ageing and health," Fact sheet, 2023. [Online]. Available: https://www.who.int/news-room/fact-sheets/detail/ageing-and-health',
    'World Health Organization, "Social isolation and loneliness among older people," WHO, Geneva, 2023. [Online]. Available: https://www.who.int/publications/i/item/9789240053552',
    'D. L. Surkalim, M. Luo, R. Eres, K. Gebel, H. van der Ploeg, A. Bauman, and D. Ding, "The prevalence of loneliness across 113 countries: Systematic review and meta-analysis," BMJ, vol. 376, e067068, 2022.',
    'S. J. Czaja, W. R. Boot, N. Charness, and W. A. Rogers, Designing for Older Adults: Principles and Creative Human Factors Approaches, 3rd ed. Boca Raton, FL, USA: CRC Press, 2019.',
    'Honor Technology Inc., "Honor: Professional in-home care services," 2023. [Online]. Available: https://www.joinhonor.com',
    'Papa Inc., "Papa: Companionship and assistance for older adults," 2023. [Online]. Available: https://www.papa.com',
    'CareZone Inc., "CareZone: Medication management and care coordination," 2023. [Online]. Available: https://carezone.com',
    'smartpatient GmbH, "MyTherapy: Medication reminder and health tracker," 2023. [Online]. Available: https://www.mytherapyapp.com',
    'Y. R. Chen and P. J. Schulz, "The effect of information communication technology interventions on reducing social isolation in the elderly: A systematic review," J. Med. Internet Res., vol. 18, no. 1, e18, 2016.',
    "R. S. Pressman and B. R. Maxim, Software Engineering: A Practitioner's Approach, 9th ed. New York, NY, USA: McGraw-Hill Education, 2020.",
    'R. T. Fielding, "Architectural styles and the design of network-based software architectures," Ph.D. dissertation, Univ. of California, Irvine, CA, USA, 2000.',
    'M. Jones, J. Bradley, and N. Sakimura, "JSON Web Token (JWT)," RFC 7519, Internet Engineering Task Force, 2015.',
    'N. Provos and D. Mazières, "A future-adaptable password scheme," in Proc. USENIX Annu. Tech. Conf., FREENIX Track, 1999, pp. 81-91.',
    'Socket.IO, "Socket.IO documentation," 2024. [Online]. Available: https://socket.io/docs/v4',
    'Google LLC, "Firebase Cloud Messaging," 2023. [Online]. Available: https://firebase.google.com/docs/cloud-messaging',
    'Google LLC, "Jetpack Compose," 2024. [Online]. Available: https://developer.android.com/compose',
    'I. Sommerville, Software Engineering, 10th ed. Harlow, U.K.: Pearson Education, 2016.',
    'M. Cohn, Succeeding with Agile: Software Development Using Scrum. Boston, MA, USA: Addison-Wesley, 2009.',
    'J. Brooke, "SUS: A \'quick and dirty\' usability scale," in Usability Evaluation in Industry, P. W. Jordan, B. Thomas, B. A. Weerdmeester, and I. L. McClelland, Eds. London, U.K.: Taylor & Francis, 1996, pp. 189-194.',
    'J. Sauro, A Practical Guide to the System Usability Scale: Background, Benchmarks and Best Practices. Denver, CO, USA: Measuring Usability LLC, 2011.',
]
