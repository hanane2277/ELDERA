# Chapter 5: the student's humanized texts (27 Nov 2026), with meaning fixes (marked "fix").
# P26 and P27 (UAT results) are my texts, which the student accepted without humanizing; P28 is the humanized summary
# with the UAT result added.
H5 = {
    'P1': 'This chapter details the implementation and testing of the Smart Elder Care Mobile Application within PSM 2. The design '
          'produced in Chapter 4 was developed using 4 Scrum Sprints: user management, care services, communication and safety, and '
          'monitoring and release. It first outlines the development environment, and then details how the core functionality of the '
          'system was coded, including relevant source code. It then shows the interface for each core function, for each user type. '
          'Implementation adaptations to the PSM 1 design are next outlined. Finally, the different types of system testing, namely '
          'automated unit and integration testing, black box testing with equivalence partitioning and boundary value analysis, and '
          'user acceptance testing with typical users, are explored.',
          # fix: the Sprint names
    'P2': 'As detailed in Table 3.1 and Table 3.2, the system was developed using a Windows 11 laptop. The Android mobile application was '
          'coded in Kotlin with Jetpack Compose, within Android Studio. It was tested both using the Android Emulator (Android 17, API '
          '37) and real Android mobile devices. The back-end was coded in JavaScript and used Node.js 24 along with Express 5 within '
          'Visual Studio Code. During the project, the MySQL 8.4 database was also contained within a Docker container. Consequently, by '
          'employing just one command it was possible to re-create the identical database, including all of the tables and the initial '
          'admin user. Figure 5.1 shows Android Studio with the project and the emulator, Figure 5.2 shows the MySQL database '
          'running in Docker Desktop, and Figure 5.3 shows the back-end server started and connected to the database.',
    'P3': 'At the end of Sprint 4, the back-end and database were deployed on the Railway cloud. An APK (version 1.0.4) file for the '
          'Android mobile application was then produced as a signed release. This APK communicates with the online server. '
          'Consequently, this application can be successfully installed on any Android device (minimum Android 8.0) and accessed from '
          'anywhere that has internet access, without needing a background computer. This was the version utilised for both the '
          'screenshots and for user acceptance testing.',
    'P4': 'The source code is split into three sections corresponding to the three levels of the three-tier architecture (presented in '
          'Chapter 4). These are the Android mobile application (presentation), the Node.js back-end (business logic) and the MySQL '
          'database script (data). Client-server communication is achieved via a RESTful API secured with JSON Web Tokens, as well as '
          'via a Socket.IO link for live message sending. Further detail is provided below regarding the coding of the key functionality.',
    'P5': 'The back-end is organised in levels (Figure 5.4). Firstly, an application route specifies the address at which the function '
          'can be accessed. Validation then ensures that the data being sent is correct. Following this, there is an authentication and '
          'user role verification process. Next, the business logic is processed by a service and finally, a repository executes SQL '
          'queries (with parameters) on the database. There is a separate module for each system feature (such as authentication, '
          'requests, SOS, medications and wellbeing) and each of these modules contains the aforementioned levels. As each level has a '
          'distinct purpose, individual levels could be tested and amended in isolation throughout the Sprints.',
          # fix: "applications" -> "requests", "drugs and health" -> "medications and wellbeing"
    'P6': 'Figure 5.5 shows the authentication middleware. Following a successful login, the server produces a JSON Web Token (JWT) '
          'containing information about the user, including their role. This is included with each request and verified by the '
          'middleware, prior to other code being accessed. The ‘authorize’ function then confirms that the user’s role has '
          'permission to access a particular service, e.g. only an administrator can approve caregivers. Figure 5.6 shows the '
          'authentication service. Users may log in via email, phone number or username. Their password is then compared with its '
          'stored bcrypt hash, and the password itself is never saved. Should a user require a new password, a 6-digit temporary code '
          'that is valid for 15 minutes is generated and saved as a hash. This code is then emailed to the user.',
          # fix: figure sentences; "the administration can authorise care providers"; "pre-located" hash; 15 minutes
    'P7': 'The caregiver recommendation (UC007), shown in Figure 5.7, represents the first rule-based artificial intelligence feature. '
          'Four procedures are undertaken. Initially, only approved, active, available and non-busy caregivers are considered. '
          'Furthermore, the distance between each caregiver and the service location is calculated from their GPS co-ordinates through '
          'the Haversine formula, and only those within 10 km are included. Next, each caregiver is awarded a score out of 100. Distance '
          'contributes 42.86 %, rating 35.71 % and experience 21.43 %. These percentages are derived from the PSM 1 values of 30, 25 and '
          '15, which were adjusted after availability became a filter instead of a weighted criterion. Caregivers without ratings are '
          'treated as having an average rating, and experience is counted up to a maximum of 20 years. Thirdly, caregivers are placed in '
          'order of their scores. Where there is a tie, priority is given to the higher rated and then to the closer caregiver. Lastly, '
          'the top 5 caregivers are provided to the elderly person. For instance, a caregiver 2 km away, with a 4.5 star rating and 8 '
          'years of experience, would achieve a score of 75. The weights were not learned from data, because no data existed before '
          'the system was used; they were set in the PSM 1 design, with proximity weighted highest because a care visit or an '
          'emergency depends on how quickly the caregiver can arrive, followed by the rating given by other users and the years of '
          'experience. They can be checked and adjusted once real usage data is available.',
          # fix: "role-based" -> "rule-based"; "available"; availability became a filter; new caregivers; "care provider" -> "caregiver"
    'P8': 'Being able to save the ranked list of caregivers enabled requests to be forwarded automatically (Figure 5.8). If the chosen '
          'caregiver refuses a request, or fails to respond within 30 minutes, the request is automatically offered to the next '
          'caregiver on the list. The elderly person is also informed of this change and so does not need to choose a caregiver again. '
          'An automated task checks every minute for offers that have not been answered.',
          # fix: "auto-assigned" (it is offered, not assigned)
    'P9': 'If the elderly person presses and holds the SOS button for 3 seconds, an SOS alert is transmitted to the server along with the '
          'elderly person’s current GPS co-ordinates. The server then identifies who should be informed of the SOS (Figure 5.9). This '
          'includes the caregivers currently allocated to the elderly person, available caregivers within 10 km, plus all approved '
          'family members. Should a user press SOS while an alert is still active, the existing alert is returned, so no-one is informed '
          'more than once. However, if the phone has no internet access, the alert cannot be sent to the server. Consequently, the '
          'application directly sends an SMS to the emergency contact containing the elderly person’s name, address and a map link '
          '(Figure 5.10).',
          # fix: press and hold; "the existing message is re-sent" (it is not sent again)
    'P10': 'Accurate minute-level medicine reminders needed to be generated despite a potential lack of internet access. Therefore, the '
           'phone itself is used to set precise Android system alarms (Figure 5.11). Information regarding the medicines and associated '
           'times is obtained from the server. Upon activation, a full-screen page displays and reads aloud the relevant medicine. '
           'Failure to respond to the initial reminder results in a second reminder 15 minutes later. Should no response occur to this, '
           'the dose is recorded as missed. Responses are saved on the phone and uploaded to the server when there is internet access. '
           'On the server, the missed dose is then documented and the relevant family members are alerted (Figure 5.12).',
    'P11': 'A single function generates all system notifications (Figure 5.13). After being stored in the database, they are always '
           'listed in the app. They are then instantly delivered using either Socket.IO (if the app is open) or Firebase Cloud Messaging '
           '(as a push notification if the app is closed). Socket.IO is also used for the chat feature (Figure 5.14). The connection to '
           'the server is accepted only with a valid JWT. Chat messages are then stored and simultaneously delivered to both parties, and '
           'an acknowledgement is given to the sender. Users can only communicate with those they are connected to; for example, elderly '
           'people can chat with approved family members and with caregivers who have had a request with them.',
           # fix: "a user must enter a valid JWT" (the app sends it)
    'P12': 'The second rule-based AI feature is the wellbeing insight (Figure 5.15). It analyses five kinds of everyday data to produce '
           'an overall risk score on a scale of 0-100. These are: the mood answers of the last 3 days (weighted 30); the missed '
           'medicine doses of the last 3 days (weighted 25); the SOS alerts of the last 7 days (weighted 15); the time since the app was '
           'last used (weighted 15); and the share of health readings out of the normal range in the last 3 days (weighted 15). The value '
           'of each of these is converted to a 0-1 scale and then weighted. Scores are categorised as Low (below 30), Medium (30-59) and '
           'High (60 or more). Furthermore, as each part of the score comes from one kind of data, the model produces a simple statement '
           'for each factor that adds points, for example "Said Not well on 2 of the last 3 days". This means that family members can '
           'recognise why an elevated score has been reached. Due to the lack of data for training, and so that family members can '
           'understand and be confident in the alert, a machine learning model was not applied. The wellbeing score is an early '
           'warning for the family and not a medical or clinical diagnosis; its weights and limits were set by rules for home use and '
           'have not been validated against clinical outcomes.',
           # fix: "health insights" -> wellbeing insight; "uncollected medication" -> missed doses; "sensor results" -> health readings
    'P13': 'Every 15 minutes a server process computes the wellbeing score for each elderly person (Figure 5.16). If it is Medium or '
           'High, the approved family members are alerted and informed of the contributing factors. This occurs at most once per day; on '
           'the same day, however, another alert is issued if the level rises to High. The same server process also issues a ‘no '
           'news’ alert if an elderly person has neither opened the app nor responded to the mood question by 12:00. Blood pressure '
           'and blood sugar readings are classified as Low, Normal or High with defined limits suitable for home use (Figure 5.17). '
           'Should an out-of-range reading be recorded, family members are alerted.',
           # fix: "health insight score"; "has not accessed the app and failed" -> neither ... nor; "Health sensors" -> readings
    'P14': 'The Android app is designed using the Model-View-ViewModel (MVVM) architectural approach, and each app feature includes a '
           'repository. The repository (Figure 5.18) is the sole component interacting with the server and uses Retrofit to access the '
           'RESTful API. It converts all responses and errors into a single result format. The ViewModel (Figure 5.19) maintains the '
           'screen data, validates user entries and interacts with the repository. The screen (Figure 5.20) is constructed using Jetpack '
           'Compose and displays the data. It relays user interaction to the ViewModel. By structuring the app in this way, ViewModels '
           'and repositories could be tested automatically, without requiring a mobile phone.',
           # fix: Figure 5.18 reference
    'P15': 'Below are the interfaces of the developed app (version 1.0.4). Relative to the PSM 1 prototypes (Chapter 4), the interface '
           'has been re-designed with elderly people in mind. Features include: a soothing green and white colour palette; enlarged text '
           'and buttons; an icon representing each available function; pictures for options; and speaker buttons which read information '
           'aloud for those with limited reading ability.',
    'P16': 'All users initially view the login interface, where they can enter their email, phone number or username (Figure 5.21). '
           'Newly registered people choose their role and then complete the relevant registration form. Individuals can also reset their '
           'password via a code which is emailed to them (Figure 5.22).',
    'P17': 'As shown in Figure 5.23, the elderly user dashboard has the SOS card at the top. Below this is the daily prompt "How do you '
           'feel today?" with 3 faces, and each function is presented on a separate row. Once the elderly person has selected what '
           'assistance is required, together with the date and time, the 5 most suitable caregivers are displayed along with their scores '
           '(Figure 5.24). If the elderly person presses and holds the SOS button for 3 seconds, the location and the people informed of '
           'the alert are then displayed on the status screen; when there is no internet connection, a text message is sent instead '
           '(Figure 5.25). Figure 5.26 illustrates the medicine list with today’s doses, the full-screen reminder and the My Health '
           'screen, which contains blood pressure and blood sugar readings. Figure 5.27 displays the chat screen, which has pre-set '
           'replies, and the My Family screen, which allows link requests to be accepted or declined.',
           # fix: "top navigation bar" -> SOS card; Figure 5.25 reference; text message is sent instead
    'P18': 'Caregiver availability can be enabled via the dashboard. Information is then received regarding new service and companionship '
           'requests, including the distance and the time by which the caregiver should respond (Figure 5.28). The caregiver can then '
           'start and complete the service from the request details. If an elderly user raises an SOS, the caregiver receives the '
           'emergency alert with its location and can mark it as handled.',
           # fix: "will see and log the incident" -> receives the alert and marks it as handled
    'P19': 'A family member can send a link request using either the elderly person’s username or mobile number. After the elderly '
           'person accepts, the family dashboard displays information concerning their relative, including their current mood, today’s '
           'medication and the next care visit. It also provides the updates of the past 14 days (Figure 5.29). The Wellbeing card shows '
           'the wellbeing level, score and reasons, with a bar for each factor, and the health card provides the latest health readings '
           '(Figure 5.30).',
           # fix: "future date of care" -> next care visit; "a graph" -> a bar for each factor
    'P20': 'The administrator panel consists of 3 tabs (Figure 5.31): Users, which allows accounts to be viewed, amended, deactivated and '
           'activated; Pending, which enables caregivers to be approved or rejected with a reason; and Requests, which allows the '
           'administrator to track all service and companionship requests and their current status.',
    'P21': 'Whilst implementing the system, omissions and inconsistencies were identified within the PSM 1 design. Further enhancements '
           'were also identified during Sprint Reviews. All amendments were recorded as change requests, together with the associated '
           'justification. Both the SRS and SDD were then updated to Version 2.0. Key modifications are summarised in Table 5.1 below.',
    'P22': 'The system was tested at 3 different levels. Automated unit and integration testing checked the code after every change. Black '
           'box testing evaluated the input rules of the core use cases, applying both equivalence partitioning and boundary value '
           'analysis. User acceptance testing involved representative users, to ensure that the application did indeed fulfil their '
           'requirements. Detailed test cases and outcomes can be seen within the Software Test Document (STD).',
    'P23': 'Back-end testing involved Jest and Supertest. These allow genuine HTTP requests to be sent to the back-end, which accesses a '
           'dedicated test database. The responses and database content are then verified. Pure functions, e.g. the recommendation score '
           'and the wellbeing model, were also tested directly using worked examples (Figure 5.32). Android ViewModels and repositories '
           'were tested using JUnit alongside a mock web server. The database script was in turn tested using SQL tests. Testing occurred '
           'after every system change, and additional tests were developed as each Sprint progressed (Table 5.2). At the end of Sprint 4, '
           'all 261 back-end and 86 Android tests were successful (Figure 5.33).',
           # fix: Table 5.2 reference
    'P24': 'Black-box testing involved assessing the system from an external perspective, interacting with it via the API. Equivalence '
           'partitioning (EP) groups together inputs that should be handled by the system in the same manner, for instance a correct '
           'password and a password that does not contain a number, and one member of each group is then tested. Boundary value analysis '
           '(BVA) tests the values on each boundary and just beyond it. For example, the duration requested for a service could be 14, 15, '
           '720 and 721 minutes. Similarly, blood sugar levels may be 600 and 601 mg/dL. A script executed the 88 test cases on the actual '
           'server and database, and all tests were successful. Table 5.3 outlines the test cases grouped by use case. The full set of '
           'test cases can be found in the STD.',
           # fix: EP tests one member of each class (a correct password and a password without a digit are two classes)
    'P25': 'User acceptance testing (UAT) involved trialling the system with typical users from the three user categories: elderly users, '
           'family members and caregivers. The release version of the application was installed on an Android phone for each participant '
           '(their own phone where possible), and '
           'the participants then created their own account and completed realistic scenarios without help, such as requesting a '
           'service, adding a medicine, sending and cancelling an SOS alert, linking to a relative and reviewing the wellbeing score. Each '
           'scenario was recorded as completed independently, completed with a hint, or not completed. Having completed the scenarios, '
           'the participants answered a questionnaire comprising the ten questions of the System Usability Scale (SUS) and four further '
           'ELDERA-specific questions. Acceptance was deemed successful if 80 % or more of the scenarios were completed independently and '
           'if the average SUS score was 68 or above, which reflects the average usability of software products.',
           # fix: the student installed the APK (UAT plan); some participants have iPhones, so not always their own phone
    'P28': 'This chapter described the development and testing of the Smart Elder Care Mobile Application. The application was developed '
           'for Android with Kotlin and Jetpack Compose. A multi-layered back-end was constructed using Node.js and Express.js, whilst data '
           'was stored in a MySQL database, and the system was hosted on a cloud platform. Key functionality, including the two rule-based '
           'AI features for caregiver recommendations and wellbeing analysis, the SOS alert with its offline text message and the offline '
           'medication reminders, was detailed along with the relevant code. Screens for all user roles were illustrated, and the '
           'differences between the system and the PSM 1 design were outlined. The system successfully passed all automated and black-box '
           'tests. It was also trialled by 21 typical users, reaching a mean SUS score of 82.1, with 83.3 % of the tasks completed without '
           'help. The next chapter concludes the project.',
           # fix: "offline text message and medication reminder based SOS alert" (two separate features); UAT result; last sentence
    'P27': 'The mean SUS score of all participants was 82.1 out of 100 and the median was 90, which is well above the average of 68. One caregiver gave a SUS score of 0, by choosing the most negative answer to every question, although the same participant did all tasks without help and gave the highest mark to all ELDERA questions; this is why the median is also reported. In the ELDERA questions (Table 5.5), the participants agreed that the text and buttons were large and clear (4.71 out of 5), that the pictures, icons and speaker buttons helped them (4.76), and that they or their relative would feel safer with the emergency button and the family alerts (4.67). The wellbeing score was rated slightly lower (4.33), which shows that its explanation could be made clearer. Both acceptance criteria were met: 83.3 % of the tasks were done without help, and the mean SUS score was above 68. The complete results are given in the STD. One participant of the elderly user group (P16) was aged 45-59, younger than the 60 years used for elderly users in the SRS, and took part as a representative of that group. Without P16, 82.9 % of the tasks were completed without help, the mean SUS score was 81.2 and the elderly group completed 86.7 % of its tasks without help, so both acceptance criteria are still met. No administrator took part in the UAT; the administrator functions were tested by the functional and black-box tests only, and their usability was not evaluated with users.',  # my UAT text + the supervisor's review (P16, no administrator in the UAT)
}
