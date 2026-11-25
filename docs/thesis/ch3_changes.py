# Chapter 3 (FYP2): only the added or updated parts of the FYP1 Chapter 3. Everything else stays exactly as in FYP1.
#   python ch3_changes.py <output.docx>
import sys
from ch1_changes import build

CHANGES = [
    ('1', '3.2.3 Justification of Chosen Methodology — paragraph 2 (iterative development), last two sentences', 'Tense',
     'This will be especially useful when building the modules for ELDERA, such as the SOS button, Medication Reminders, and AI-based '
     'Caregiver Recommendation System. Each module will have its own set of sprints to allow for independent review and testing prior to '
     'being integrated into one application.',
     ['This was especially useful when building the modules for ELDERA, such as the SOS button, Medication Reminders, and AI-based '
      'Caregiver Recommendation System. Each module was built within a Sprint, which allowed independent review and testing prior to '
      'being integrated into one application.'], 'The Sprints have now taken place.', False),

    ('2', '3.3 Scrum Sprint Plan — paragraph 1, last sentence', 'Tense',
     'PSM 2 will consist of four development Sprints, each lasting approximately three weeks, in which the application will be '
     'implemented incrementally.',
     ['PSM 2 consisted of four development Sprints, in which the application was implemented incrementally.'],
     'Past tense. "each lasting approximately three weeks" is no longer exact: the Sprints followed the schedule in the PSM 2 Gantt chart (Appendix A).', False),

    ('3', '3.3 Scrum Sprint Plan — paragraph 2, first two sentences', 'Tense',
     'Unlike a sequential approach, each development Sprint will deliver a working, tested increment of the ELDERA application rather '
     'than a single project phase. At the end of each Sprint, the increment will be demonstrated in a Sprint Review and the process will '
     'be improved through a Sprint Retrospective.',
     ['Unlike a sequential approach, each development Sprint delivered a working, tested increment of the ELDERA application rather than '
      'a single project phase. At the end of each Sprint, the increment was demonstrated in a Sprint Review and the process was improved '
      'through a Sprint Retrospective.'], 'Past tense.', False),

    ('4', '3.3 Scrum Sprint Plan — NEW sentence at the END of paragraph 2', 'Added sentence', None,
     ['In practice, every Sprint Review included hands-on testing of the increment on an Android device, and the design changes found '
      'necessary during the Sprints were recorded as change requests, which are described in Chapter 5.'],
     'How the Sprint Reviews actually worked (manual test guides, CHANGES.md).', True),

    ('5', '3.3.2 Sprint 1: User Management Increment — whole paragraph', 'Updated (tense + what was added)',
     'The first development Sprint will deliver the foundation of the application. It will implement user registration and authentication '
     'with role-based access control, profile management for the four user roles (elderly user, caregiver, family member, and '
     'administrator), caregiver approval, and the initial database implementation. At the end of this Sprint, a working increment that '
     'allows users to register, log in, and manage their profiles will be demonstrated and reviewed.',
     ['The first development Sprint delivered the foundation of the application. It implemented user registration and authentication with '
      'role-based access control, profile management for the four user roles (elderly user, caregiver, family member, and administrator), '
      'caregiver approval, and the initial database implementation. During this Sprint, logging in with a phone number or username and a '
      'password reset by email were also added, because many elderly users do not remember an email address. At the end of this Sprint, '
      'a working increment that allows users to register, log in, and manage their profiles was demonstrated and reviewed.'],
     'Past tense; CR-25 and CR-26 were added in Sprint 1. The added sentence is the only new writing.', True),

    ('6', '3.3.3 Sprint 2: Care Services Increment — whole paragraph', 'Updated (tense + what was added)',
     'The second Sprint will implement the core care-related features of the system. These include service request management, the '
     'companionship request feature, the rule-based AI caregiver recommendation system that ranks caregivers by availability, location, '
     'rating, and experience, and the handling of caregiver responses to requests. The increment produced in this Sprint will enable an '
     'elderly user to submit a request and receive a ranked list of recommended caregivers.',
     ['The second Sprint implemented the core care-related features of the system. These include service request management, the '
      'companionship request feature, the rule-based AI caregiver recommendation system that ranks available caregivers by location, '
      'rating, and experience, and the handling of caregiver responses to requests. In addition, a declined request is now passed '
      'automatically to the next recommended caregiver, the caregiver can start and complete a service, and the elderly user can rate '
      'the caregiver afterwards. The increment produced in this Sprint enables an elderly user to submit a request and receive a ranked '
      'list of recommended caregivers.'],
     'Past tense; CR-02, CR-04, CR-28 (UC021, UC022). The "In addition" sentence is the new writing.', True),

    ('7', '3.3.4 Sprint 3: Communication and Safety Increment — whole paragraph', 'Updated (tense + what was added)',
     'The third Sprint will deliver the communication and safety features of the application. These include the messaging function between '
     'users, the emergency SOS alert system, the medication reminder system, and the notification system. The Sprint Review at the end of '
     'this iteration will demonstrate real-time communication between users, as well as emergency alerts sent to caregivers and family '
     'members.',
     ['The third Sprint delivered the communication and safety features of the application. These include the messaging function between '
      'users, the emergency SOS alert system, the medication reminder system, and the notification system. The medication reminders were '
      'built to ring on the phone even without internet, and users can now add and change the medicines themselves. The Sprint Review at '
      'the end of this iteration demonstrated real-time communication between users, as well as emergency alerts sent to caregivers and '
      'family members.'],
     'Past tense; CR-07 (UC023), CR-30. The middle sentence is the new writing.', True),

    ('8', '3.3.5 Sprint 4: Monitoring, Integration and Release — whole paragraph', 'Updated (tense + what was added)',
     'The final Sprint will implement the family monitoring dashboard and the administrator\'s request-monitoring features, will integrate '
     'all modules, and will carry out system-level functional testing and user acceptance testing with representative users. Defects '
     'identified during testing will be added to the Sprint Backlog and resolved within the Sprint. The Sprint will conclude with the '
     'deployment of the complete application on a physical Android device and the preparation of the PSM 2 report.',
     ['The final Sprint implemented the family monitoring dashboard and the administrator\'s request-monitoring features, integrated all '
      'modules, and carried out system-level functional testing and user acceptance testing with representative users. Defects identified '
      'during testing were added to the Sprint Backlog and resolved within the Sprint. Family linking was changed so that the elderly user '
      'must approve each family member, and four further features were added at the request of the student\'s own review: a daily mood '
      'check-in, the rule-based wellbeing insight, an emergency text message when there is no internet, and blood pressure and blood '
      'sugar readings. The interface was also redesigned to be clearer for elderly users. The Sprint concluded with the deployment of the '
      'back end on a cloud platform, the installation of the complete application on physical Android devices, and the preparation of the '
      'PSM 2 report.'],
     'Past tense; CR-08, CR-33 to CR-41, CR-43. The sentences from "Family linking" to "elderly users." are new writing; the last sentence '
     'is updated because the app runs against an online server.', True),

    ('9', '3.4.1 Work Breakdown Structure — paragraph 2', 'Tense',
     'and four development Sprints, to be carried out during PSM 2. [...] while each development Sprint groups the user stories that will '
     'deliver a specific increment of the application',
     ['and four development Sprints, carried out during PSM 2. [...] while each development Sprint groups the user stories that delivered '
      'a specific increment of the application'], 'Past tense (two places).', False),

    ('10', '3.5 Technology Used Description — NEW subsections after 3.5.5 draw.io (new tools used in PSM 2)', 'New subsections', None,
     ['3.5.6 Docker Desktop',
      'Docker Desktop is a tool that runs software in isolated containers, so that the same environment can be created on any computer '
      'with one command (Docker, 2024). In the Smart Elder Care Mobile Application, the MySQL database was run in a Docker container that '
      'is described in a single configuration file. This made it possible to rebuild the complete database, with its tables and the '
      'first administrator account, in a few seconds, and to use a separate copy of the database for automated testing.',
      '3.5.7 Git',
      'Git is a version control system that records every change made to the source code (Chacon & Straub, 2014). All the code and '
      'documents of the project were kept in a Git repository, and every completed piece of work was saved as a commit with a short '
      'description, which made it possible to follow the progress of each Sprint and to return to an earlier version when needed.',
      '3.5.8 Jest and Supertest',
      'Jest is a JavaScript testing framework, and Supertest is a library that sends HTTP requests to a Node.js server inside a test (Jest, '
      '2024). Together they were used to write automated tests for every RESTful API endpoint of the back end. The tests run against a '
      'separate test database, so they can be repeated after every change to make sure that nothing that worked before has been broken.',
      '3.5.9 Railway',
      'Railway is a cloud platform that runs web applications and databases on the internet (Railway, 2024). At the end of PSM 2, the '
      'back end and the MySQL database of the Smart Elder Care Mobile Application were deployed on Railway, so that the application can '
      'be installed on any Android phone and used from any location, without a computer running in the background.'],
     'Tools that were used in PSM 2 but are not in FYP1. New references: Docker (2024), Chacon & Straub (2014), Jest (2024), Railway (2024).', True),

    ('11', 'Table 3.1 Development Hardware Requirements — NEW row 7 at the end', 'Added table row', None,
     ['7 | Android Emulator | Android 17 (API Level 37) system image | To test the application on a virtual Android device when a physical device is not connected'],
     'The emulator was used for most testing and all screenshots.', False),

    ('12', 'Table 3.2 Software Requirements — Version column of four rows', 'Updated (versions used)',
     'Kotlin: Latest stable version | Node.js: Version 14.0 or above | Express.js: Latest stable version | MySQL: Version 8.0 or above | '
     'Android SDK: API Level 26 or above | JDK: Version 11 or above',
     ['Kotlin: Version 2.4 | Node.js: Version 24 LTS | Express.js: Version 5 | MySQL: Version 8.4 LTS | Android SDK: API Level 26 (minimum) '
      'to 37 (target) | JDK: Version 21'],
     'The versions actually used (CHANGES.md section D). Node.js 14 and JDK 11 are no longer supported.', False),

    ('13', 'Table 3.2 Software Requirements — NEW rows 13 to 17 at the end', 'Added table rows', None,
     ['13 | Docker Desktop | Latest stable version | Runs the MySQL database in a container for development and testing',
      '14 | Git | Latest stable version | Version control for the source code and documents',
      '15 | Jest and Supertest | Jest 29, Supertest 7 | Automated testing of the back-end RESTful API',
      '16 | Socket.IO | Version 4 | Real-time chat and notifications between the server and the mobile application',
      '17 | Firebase Cloud Messaging | Firebase BoM 35 | Push notifications to Android devices'],
     'Software used in PSM 2.', False),

    ('14', '3.7 Chapter Summary — words changed in one sentence', 'Tense',
     'followed by four development Sprints to be carried out during PSM 2',
     ['followed by four development Sprints carried out during PSM 2'], 'Past tense.', False),

    ('15', 'References — four NEW entries (alphabetical order)', 'Added references', None,
     ['Chacon, S., & Straub, B. (2014). Pro Git (2nd ed.). Apress. https://git-scm.com/book',
      'Docker. (2024). Docker Desktop documentation. Docker Inc. https://docs.docker.com/desktop',
      'Jest. (2024). Jest: Delightful JavaScript testing. Meta Open Source. https://jestjs.io',
      'Railway. (2024). Railway documentation. Railway Corporation. https://docs.railway.com'],
     'For change 10.', False),
]

if __name__ == '__main__':
    build(sys.argv[1], 'Chapter 3', CHANGES)
    print('saved', sys.argv[1])
