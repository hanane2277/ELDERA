# Second version of the short paper, written in the student's own style (taken from her humanized thesis chapters:
# British spelling, "Furthermore", "Consequently", "elderly people", passive voice, shorter sentences). Facts, numbers,
# citations, figure and table references are exactly those of paper_text.py; only the wording differs.
import copy
from paper_text import TITLE, AUTHOR, RUNNING_HEAD, FIRST_HEAD, AFFILIATION, KEYWORDS, REFERENCES, BODY as _BODY

ABSTRACT = (
    'Elderly people who live alone, or who have little support from their families, face a number of risks every day. An emergency '
    'may not be reported in time, medication can be forgotten, it is difficult to locate suitable carers, and families who live far '
    'away often only become aware of problems at a late stage. Current applications tend to address only one of these needs and '
    'can be difficult for older people to use. This paper presents ELDERA, the Smart Elder Care Mobile Application, a native Android '
    'application which connects elderly users, family members, caregivers and administrators within one system. It provides service '
    'and companionship requests, a rule-based AI caregiver recommendation, an SOS alert which is activated by holding a button and '
    'which falls back to a text message when there is no internet, offline medication reminders, real-time chat and notifications, '
    'a family monitoring dashboard, a daily mood check-in, blood pressure and blood sugar readings, and an explainable rule-based '
    'wellbeing score which warns the family at an early stage. The system was developed using Scrum over four Sprints with Kotlin '
    'and Jetpack Compose, Node.js with Express.js and MySQL, and was then hosted on a cloud platform. It passed 261 automated '
    'back-end tests, 86 Android tests and 88 black-box test cases. Within user acceptance testing with 21 elderly users, family '
    'members and caregivers, 83.3 % of the tasks were completed without help and the mean System Usability Scale score was 82.1.')

TEXT = {
    1: 'The world\'s population is ageing rapidly. The number of people aged 65 and over is expected to more than double by 2050 [1], '
       'and many older adults live alone or a long way from their children. The World Health Organization states that older adults '
       'face daily challenges in relation to medication, access to care and emergency response, which can become serious when no help '
       'is available [2]. Furthermore, social isolation and loneliness are common and affect both mental and physical health [3], [4].',
    2: 'Mobile technology can help with these issues. However, most current elderly care applications focus on a single function, such '
       'as medication tracking or companionship, and so families have to use several applications together. These applications are '
       'also rarely designed for people with poor eyesight, limited digital skills or low literacy levels [5]. Five problems were '
       'therefore identified for this project: an incident such as a fall may not be reported in time, particularly without internet '
       'access; medication is forgotten without the family being aware; it is hard to find reliable caregivers who match the needs '
       'and area of the older person; families living far away only notice changes in health at a late stage; and current applications '
       'are difficult for many older people to use.',
    3: 'The aim of the project was to develop a single, easy-to-use mobile application which connects elderly users, caregivers and '
       'families. Its objectives were to elicit requirements from representative stakeholders, to design the system with clearly '
       'defined modules, to develop it with integrated care services and a rule-based AI caregiver recommendation, and to test and '
       'evaluate its usability and effectiveness. The main contributions of this paper are: (i) an integrated elderly care application '
       'for four user roles; (ii) two explainable rule-based AI functions, one which recommends caregivers and one which turns everyday '
       'information into an early warning for the family; (iii) offline safety features for emergencies and medication; and (iv) an '
       'evaluation using automated, black-box and user acceptance testing.',
    6: 'Four existing applications were reviewed. Honor connects families with trained home caregivers [6], whilst Papa provides '
       'companionship and help with daily tasks [7]. CareZone [8] and MyTherapy [9] focus on medication lists and reminders. Table I '
       'compares these applications with the proposed system. None of them combines emergency alerts, caregiver matching, medication '
       'management and family monitoring. In addition, none of them offers an AI recommendation, an early warning for the family or an '
       'emergency alert without internet. Information and communication technology has been shown to reduce social isolation amongst '
       'older adults [10], which supports the inclusion of chat and companionship within the same application.',
    7: 'Design guidelines for older adults recommend large touch targets, high contrast, simple and consistent navigation, and '
       'additional cues such as icons and sound, as ageing brings changes in vision, hearing, memory and motor control [5]. Many older '
       'people also have little experience with smartphones and some are unable to read well. Consequently, a feature which requires '
       'many steps or a lot of reading is often not used at all. These guidelines shaped the interface of ELDERA as much as the list '
       'of features did.',
    10: 'Machine learning requires a large amount of historical data, which a new system does not have, and its decisions are difficult '
        'to explain. A rule-based approach applies predefined, weighted criteria, so that every result can be traced back to its causes. '
        'This transparency is important in elderly care, where families need to trust an alert [11]. Furthermore, a rule-based model can '
        'be used from the first day, can be tested with exact expected values, and can be changed by adjusting a weight rather than by '
        'retraining. Its weakness is that the rules do not adapt to individual users by themselves, and so the weights need to be chosen '
        'carefully from the requirements; in ELDERA they are based on the survey priorities and the PSM 1 design. Both AI functions of '
        'ELDERA are therefore rule-based. The application follows a client-server architecture with a RESTful API [12] which is secured '
        'by JSON Web Tokens [13], and passwords are stored as bcrypt hashes [14]. Socket.IO maintains an open connection for instant chat '
        'and notifications [15], whilst Firebase Cloud Messaging delivers push notifications when the application is closed [16]. The '
        'Android interface was developed using Jetpack Compose [17].',
    12: 'Scrum was selected as it supports iterative and incremental development, regular feedback and changing requirements [18], [19]. '
        'During PSM 1 (Sprint 0) the requirements were gathered and the system was designed. A structured online survey of 30 elderly '
        'people, family members and caregivers, using closed and Likert-scale questions, asked about daily challenges, the use of digital '
        'care applications and the features that were wanted. The main results are presented in Table II. Emergency response and '
        'medication management were the most pressing challenges, whilst medication reminders and SOS alerts were the most wanted '
        'features. Of the respondents, 41.4 % had used an elderly care application before; however, 59.1 % of those who rated it gave 2 '
        'or less out of 5. In addition, 76.6 % rated simplicity as very important and 62.1 % were concerned about the privacy of their '
        'data. These results determined the priority of the modules and made ease of use and privacy key design requirements.',
    14: 'During PSM 2 the application was developed over four Sprints (Table III). Each Sprint delivered a tested increment which was '
        'trialled on an Android device in a Sprint Review. Design changes identified during the Sprints, for example contradictions in '
        'the PSM 1 design, were recorded as change requests, and the requirements and design documents were then updated to Version 2.0.',
    15: 'Every Sprint followed the same routine. The Sprint Backlog was taken from the user stories within the Product Backlog. The '
        'database, back-end and Android parts of each feature were then developed and tested together, and the increment was reviewed '
        'using a step-by-step test guide on the emulator and on a phone. Automated tests were written alongside the code, so that the '
        'whole test suite could be run again following every change. The source code and the documents were stored in a Git repository, '
        'and each completed piece of work was saved as a commit, which made the progress of each Sprint traceable.',
    19: 'The system has four actors. Elderly users request services and companionship, send SOS alerts, manage their medication, record '
        'their mood and health readings, chat and approve family links. Caregivers set their availability, accept or decline requests '
        'and record the progress of a service. Family members link to an elderly relative, monitor the dashboard and the wellbeing score, '
        'receive alerts and rate caregivers. Administrators manage users, approve caregivers and monitor requests. The final design '
        'contains 28 use cases (Fig. 1), eight of which were added during PSM 2.',
    22: 'ELDERA uses a three-tier client-server architecture (Fig. 2). The presentation tier is the Android application, which was '
        'developed with Kotlin and Jetpack Compose using the Model-View-ViewModel pattern, with a repository for each feature. The '
        'business logic tier is a Node.js and Express.js server which is organised in layers: each request passes through a route, input '
        'validation, an authentication and role check, a service containing the business rules and a repository with parameterised SQL. '
        'The server also runs the two AI functions and the scheduled jobs. The data tier is a MySQL database with sixteen tables, whose '
        'integrity is also enforced by keys and check constraints. External services provide push notifications, email for password '
        'reset codes and the mobile network for emergency text messages. The server and database were hosted on the Railway cloud '
        'platform, so that the application can be used from anywhere.',
    25: 'Usability was the most important quality. Every main function must be reachable within three taps from the home screen, every '
        'action is represented by an icon and a picture, the elderly user\'s screens can be read aloud, and the text colours comply with '
        'the WCAG 2.1 AA contrast ratio. In terms of performance, the system must respond within three seconds under normal network '
        'conditions, an SOS alert must reach the helpers within five seconds, and reminders must sound at the scheduled minute. In terms '
        'of security, all requests are authenticated with JSON Web Tokens, access is checked by role, and personal and health data are '
        'only visible to a family member after the elderly user has approved the link. The application supports Android 8.0 and later.',
    27: 'The PSM 1 design contained seven entities. During implementation the database grew to sixteen tables (Fig. 3). All accounts are '
        'stored in one users table with a role, and the fields of each role are checked by constraints. The medication reminder was '
        'divided into three tables: the medicine, its daily times and a log recording every dose as taken or missed. Family links now '
        'have their own table which records the elderly user\'s approval. In addition, new tables store ratings, device tokens, password '
        'reset codes, mood answers, health readings and the wellbeing alerts already sent, so that a family is not alerted twice on the '
        'same day.',
    31: 'When an elderly user requests a service or companionship, the recommendation engine works in four steps. Firstly, hard rules only '
        'keep caregivers who are approved, active, available and not busy at the requested time. The distance between each caregiver and '
        'the location of the service is calculated from GPS positions using the Haversine formula, and only caregivers within 10 km '
        'remain. Secondly, each caregiver is given a score from 0 to 100 based on three normalised criteria (Table IV). The PSM 1 design '
        'weighted availability, proximity, rating and experience at 30, 30, 25 and 15; as availability became a filter, the remaining '
        'three weights were re-normalised. Thirdly, caregivers are ranked by score, and ties are broken by rating and then by distance. '
        'Lastly, the top five are displayed with their scores and stored with the request. For example, a caregiver who is 2 km away '
        'with 4.5 stars and 8 years of experience achieves a score of 75.',
    33: 'Storing the ranked list allows requests to be forwarded automatically. If the selected caregiver declines, or does not respond '
        'within 30 minutes, the request is offered to the next caregiver on the list and the elderly user is informed. Consequently, the '
        'elderly user never has to repeat the selection. Following a completed service, the elderly user or a family member can rate the '
        'caregiver, and this rating is then used in future recommendations.',
    35: 'The second AI function considers everyday information together, as a careful relative would, and warns the family when a '
        'pattern is worrying, even if the elderly user never presses SOS. Five factors are converted into values between 0 and 1 and '
        'multiplied by their weights (Table V), and the total is a risk score from 0 to 100. A score below 30 is Low, 30 to 59 is Medium '
        'and 60 or more is High. As every point comes from one factor, the model produces a simple sentence for each factor which adds '
        'points, such as "Said Not well on 2 of the last 3 days" or "Missed 3 of 9 medicine doses", and this is displayed to the family '
        'alongside the score.',
    37: 'Fig. 4 illustrates the activity of the wellbeing insight, from collecting the information of the elderly user to the alerts '
        'which reach the family.',
    39: 'A scheduled job calculates the score for every elderly user every 15 minutes. When the level is Medium or High, the approved '
        'family members receive an alert with the reasons. This happens at most once a day, and again only if the level rises to High. '
        'The same job also sends a "no news" alert when an elderly user has neither opened the application nor answered the daily mood '
        'question by 12:00. Missing information, such as having no health readings, adds no points, so the model does not raise alarms '
        'about data which it does not have.',
    40: 'For example, an elderly user who answered "Not well" on each of the last three days receives 30 points from the mood factor, '
        'which is exactly the Medium limit. If the same person also missed every medicine dose during those days, 25 points are added '
        'and the score becomes 55, which is still Medium. If they then do not open the application for 30 hours, the activity factor adds '
        '7.5 points and the score of 63 becomes High. As a result, the family receives a second alert on the same day with three reasons. '
        'These cases on the level limits were also used as black-box test cases.',
    42: 'Table VI lists the main technologies and versions which were used. The Android application targets Android 17 (API level 37) '
        'and supports devices from Android 8.0, whilst the back end and database run on the Railway cloud platform.',
    44: 'The interface was designed with older users in mind. It uses a calm green and white theme, large text and buttons, a line icon '
        'for every action, pictures for every choice, and speaker buttons which read the content aloud for those who cannot read well. '
        'The elderly user\'s dashboard shows the SOS card, the question "How do you feel today?" with three faces, and one row per '
        'function (Fig. 6). In order to avoid false alarms, the SOS button must be held for three seconds. The alert is then sent, with '
        'the GPS location, to the assigned caregivers, available caregivers within 10 km and all approved family members. If the phone '
        'has no internet access, the application sends a text message containing the elderly user\'s name, address and a map link '
        'directly to the emergency contact.',
    45: 'Fig. 5 shows the SOS sequence. The server first checks whether an alert is already active, so that pressing SOS twice does not '
        'notify anyone twice. It then stores the alert with the time and location, identifies the receivers and sends each of them a '
        'notification. Helpers can open the alert, view the location on a map, call the elderly user and mark the alert as handled, which '
        'informs the others. The elderly user can also cancel the alert once they are safe.',
    48: 'Medication reminders needed to sound at the correct minute even without internet access. Therefore, they are scheduled on the '
        'phone itself using exact system alarms. A full-screen reminder displays the medicine and reads it aloud. If it is not answered, '
        'it sounds again after 15 minutes, and a second unanswered reminder records the dose as missed and alerts the family. Responses '
        'are saved on the phone and uploaded when it is online. Every notification is stored in the database and then delivered through '
        'Socket.IO while the application is open, or as a push notification when it is closed, so that no alert is lost.',
    49: 'Security was incorporated into every layer. Passwords are only stored as bcrypt hashes and must contain at least eight characters '
        'with a letter and a digit. Repeated login attempts from one network are limited, and a forgotten password is reset with a '
        'six-digit code which is valid for 15 minutes and is only stored as a hash. Every endpoint checks the user\'s role; for example, '
        'only administrators can approve caregivers, and a caregiver can only view an elderly user\'s medicines whilst caring for that '
        'person. All input is validated on the server, all database queries are parameterised, and the online server can only be '
        'accessed over HTTPS.',
    50: 'Family members can only link to an elderly relative once the relative has approved the request. The family dashboard (Fig. 7) '
        'displays today\'s mood, the medicines taken, the next care visit, the updates of the last 14 days, the wellbeing card with a bar '
        'for each factor, and the latest blood pressure and blood sugar readings with a 30-day chart.',
    52: 'Caregivers enable their availability from the dashboard and receive new requests showing the distance and the time by which they '
        'should respond (Fig. 8). After accepting a request they can view the elderly user\'s phone number and medicines, and they record '
        'the start and end of the visit, which then allows the elderly user or family to rate them. The administrator panel contains three '
        'tabs: Users, to view, edit, deactivate and activate accounts; Pending, to approve or reject caregivers with a reason which is sent '
        'to them; and Requests, to monitor all requests by status.',
    56: 'The back end was tested using Jest and Supertest, which send genuine HTTP requests to the server running on a separate test '
        'database. The pure AI functions were also tested using worked examples. The Android ViewModels and repositories were tested '
        'with JUnit and a mock web server. The tests were run after every change, and at the end of Sprint 4 all 261 back-end tests and '
        'all 86 Android tests passed. Black-box testing applied equivalence partitioning and boundary value analysis to the inputs of the '
        'main use cases, for example request durations of 14, 15, 720 and 721 minutes, ratings of 0 to 6 stars, and wellbeing scores of '
        '29, 30, 55 and 63 on the level limits. All 88 black-box test cases passed when run by a script against the real server and '
        'database (Table VII).',
    59: 'User acceptance testing (UAT) was carried out with 21 participants: 7 elderly users, 8 family members and 6 caregivers, aged from '
        'under 30 to over 70. The release version of the application was installed on an Android phone, and each participant created an '
        'account and completed realistic tasks for their role without help, such as requesting a service, adding a medicine, sending and '
        'cancelling an SOS alert, linking to a relative and explaining the wellbeing score. Each task was recorded as completed without '
        'help, completed with a hint or not completed. The participants then answered the ten questions of the System Usability Scale '
        '(SUS) [20] and four ELDERA questions. The acceptance criteria were that at least 80 % of tasks were completed without help and '
        'that the mean SUS score was at least 68, the average usability of software products [21].',
    61: 'Of the 150 tasks, 125 (83.3 %) were completed without help, 25 with a hint and none were left undone (Table VIII). The elderly '
        'users, who are the main target group, completed 87.1 % of their tasks without help; the hints were mostly needed for creating '
        'an account, adding a medicine and accepting a link request. The mean SUS score was 82.1 and the median was 90 (Fig. 9), which is '
        'well above the average of 68. One caregiver gave a score of 0 by choosing the most negative answer to every question, even '
        'though the same participant completed every task without help and gave the highest mark to all ELDERA questions. This response '
        'lowers the caregivers\' mean, which is why the median is also reported. In the ELDERA questions, the participants agreed that '
        'the text and buttons were large and clear (4.71 of 5), that the pictures, icons and speaker buttons helped them (4.76), and that '
        'the SOS button and family alerts would make them feel safer (4.67). The wellbeing score was rated slightly lower (4.33), which '
        'shows that its explanation could be clearer. Both acceptance criteria were met.',
    63: 'The results suggest that the senior-friendly design was successful. The elderly users, the group most likely to struggle with '
        'technology, had the highest share of tasks completed without help and the highest mean SUS score. Tasks which could be done in '
        'one step from the dashboard, such as the mood check-in, the SOS alert and the speaker buttons, were completed by every elderly '
        'participant without help, whereas tasks requiring a form, such as creating an account or adding a medicine, sometimes needed a '
        'hint. Family members mainly needed hints for linking to a relative and explaining the wellbeing score, which shows that these two '
        'processes should be explained more clearly within the application. The evaluation has limitations: the participants were '
        'recruited by the developer, the sessions were short, and long-term use and the accuracy of the wellbeing alerts in real life '
        'could not be measured.',
    66: 'This paper presented ELDERA, an Android application which brings service requests, caregiver recommendation, emergency alerts, '
        'medication management, communication and family monitoring for older adults together in one system. Two explainable rule-based '
        'AI functions recommend suitable caregivers and give families an early warning based on mood, medication, SOS alerts, '
        'application use and health readings. Medication reminders and the emergency text message also work without internet access. All '
        'four project objectives were achieved: the requirements were gathered from 30 stakeholders, the system was designed and '
        'developed over four Scrum Sprints, it passed all automated and black-box tests, and within user acceptance testing it achieved '
        'a mean SUS score of 82.1, with 83.3 % of tasks completed without help.',
    67: 'The system does, however, have limitations. It only runs on Android and is only available in English; most functions still '
        'require internet access; health readings are entered by hand and the limits are intended for home use rather than diagnosis; '
        'the AI rules were set by design rather than learned from data; and the user acceptance testing involved 21 participants over '
        'two days. Future work includes Kurdish and Arabic versions, an iOS version, video calls, payment for care services, fall '
        'detection and connection to medical devices and, once sufficient real data is available, a comparison of the rule-based models '
        'with machine learning models.',
}

BODY = copy.deepcopy(_BODY)
for i, text in TEXT.items():
    assert BODY[i][0] == 'p', i
    BODY[i] = ('p', text)
assert sorted(TEXT) == [i for i, x in enumerate(BODY) if x[0] == 'p'], 'every paragraph must have a styled version'
