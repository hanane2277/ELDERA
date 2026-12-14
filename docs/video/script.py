# ELDERA FYP2 video (8 minutes): part 1 = FYP1 summary on slides, part 2 = the application.
# Each scene: (id, kind, visual, narration). kind "slide" = slides.py draws it; kind "app" = a clip recorded on the emulator.
# The narration is what the student reads (or the draft voice reads); the video waits for it, plus a short pause.

SCENES = [
    # ---------------------------------------------------------------- Part 1: FYP1 summary (about 3 minutes)
    ('s01', 'slide', 'title',
     'Hello. My name is Hanane Mohsen Molla Mirzaie, and this is my final year project, ELDERA, a smart elder care mobile '
     'application, supervised by Mr. Sasan Sarbast. First I will summarise what was done in the first part of the project, and '
     'then I will show the application that was built.'),
    ('s02', 'slide', 'problem',
     'The number of older people is growing, while their children often live far away because of study or work. Many older '
     'adults live alone. They need help with medicines, emergencies, daily tasks and company. Existing apps usually cover only '
     'one of these needs, such as medication tracking or companionship, so families have to use several apps at the same time.'),
    ('s03', 'slide', 'survey',
     'To understand these needs, we ran a structured survey with elderly people, family members and caregivers. Emergency '
     'response and managing medicines were the two biggest problems, followed by transport, finding a good caregiver and '
     'loneliness. Most respondents who had used an elderly care app before were not satisfied with it.'),
    ('s04', 'slide', 'objectives',
     'The aim of the project is one easy application for elderly care. It has four objectives: to collect requirements from the '
     'stakeholders; to design the application and its modules; to develop it with Kotlin, Node.js and MySQL, including a '
     'rule-based AI that recommends caregivers; and to test it with functional testing and a user acceptance test.'),
    ('s05', 'slide', 'scope',
     'The application has four types of users. The elderly user requests services, takes medicines and can send an SOS. The '
     'family member follows their relative from a dashboard. The caregiver receives and completes requests. The administrator '
     'approves caregivers and manages the system. Each role only sees what it is allowed to see.'),
    ('s06', 'slide', 'method',
     'The project follows the Scrum method. In the first part we gathered the requirements, wrote the product backlog and '
     'planned the sprints. In the second part the application was built in sprints, and each sprint ended with a review and a '
     'test. The client is a native Android app in Kotlin; the server uses Node.js, Express and Socket.IO, with a MySQL database.'),
    ('s07', 'slide', 'design',
     'In the first part we also designed the system: the use case diagram with the four actors, the architecture of the client '
     'and the server, and the database. These designs were documented in the SRS and the SDD, and were updated to version two '
     'during development.'),
    ('s08', 'slide', 'ai',
     'The caregiver recommendation is a rule-based AI. For each request it filters the caregivers who are approved and free at '
     'that time, then gives each one a weighted score from distance, rating and experience, and shows the best ones first.'),
    ('s09', 'slide', 'part2',
     'Now let us look at the application itself.'),
    # ---------------------------------------------------------------- Part 2: the application (about 5 minutes)
    ('a01', 'app', 'login',
     'This is the login screen. The same app is used by all four roles; after login, each user sees the screens of their own '
     'role. New elderly users, family members and caregivers can register here. Let us log in as Zahra, an elderly user.'),
    ('a01b', 'app', 'register',
     'When a new user creates an account, they choose their role. Elderly users and family members can start at once. A new '
     'caregiver also enters their experience, specialization and address, but cannot receive any request until the '
     'administrator has approved them. Here, a new caregiver, Rebaz, enters his name, username, email, phone number and home '
     'address, then his years of experience and his specialization, and a password. The account is created, and the app tells '
     'him that an administrator will review it. A family member links to a relative in the same way, and the elderly user '
     'accepts the link.'),
    ('a02', 'app', 'elderly_home',
     'This is the elderly home screen. The buttons are large and the text is clear. When she opens the app, Zahra is asked how '
     'she feels today. Her answers are used for the wellbeing check that her family can see.'),
    ('a02b', 'app', 'accessible',
     'The app was designed for older users. Most screens have a speaker button that reads the text aloud, and in forms and in '
     'chat the user can speak instead of typing. The text is large, every button has a clear label, and the colours have strong '
     'contrast.'),
    ('a03', 'app', 'request',
     'Zahra needs help, so she requests a service. She chooses the type of help, the date and the time, and adds a short note.'),
    ('a04', 'app', 'recommend',
     'Now the AI recommends caregivers. They are ranked by distance, rating and experience, and only caregivers who are free '
     'at that time are shown. Zahra chooses one, and the request is sent to that caregiver.'),
    ('a05', 'app', 'caregiver',
     'This is the phone of Shilan, the caregiver. Her home screen shows her rating, her experience and whether she is available. '
     'Zahra\'s request is waiting under New Requests, with the time, the address, the distance and Zahra\'s note. Shilan '
     'accepts it, and Zahra is told at once. When Shilan arrives she starts the service, and when she has finished she marks '
     'it as completed. Back on Zahra\'s phone, the notification says the service is completed, and Zahra rates the caregiver '
     'with five stars and a short comment. This rating is used in the next recommendations.'),
    ('a05b', 'app', 'chat',
     'Zahra can chat with her caregiver about a request, and with her family. Messages arrive in real time. She can type, or '
     'press the microphone and speak her message, and she can listen to a message by pressing the speaker button.'),
    ('a06', 'app', 'medicine',
     'Zahra also manages her medicines. Each medicine has a dose and the times to take it. At those times the phone shows a '
     'reminder, and she marks the dose as taken. If she misses a dose, her family is told.'),
    ('a06b', 'app', 'health',
     'Zahra can also record her blood pressure and blood sugar after she measures them. The app shows the readings on a chart '
     'for the last thirty days, and marks readings that are too high or too low, so that she and her family can see changes over '
     'time.'),
    ('a07', 'app', 'sos',
     'In an emergency, Zahra presses and holds the SOS button. The alert is sent at once to her family with her location. If '
     'the phone has no internet, the app sends a text message to her emergency contact instead.'),
    ('a08', 'app', 'family',
     'This is the family member\'s phone. The SOS alert arrives immediately, and the family can see where Zahra is and mark the '
     'alert as handled. The family dashboard also shows her medicines, her requests, her blood pressure and sugar readings, and '
     'her wellbeing over the last days.'),
    ('a09', 'app', 'admin',
     'Finally, the administrator. A new caregiver cannot receive requests until the administrator checks and approves them. The '
     'administrator can also manage users, and follow every service request and its status.'),
    ('s10', 'slide', 'results',
     'The application was tested with fifty-six functional test cases, measured against its non-functional requirements, and '
     'tested by twenty-one users in a user acceptance test. They completed eighty-three percent of the tasks without help, and the '
     'mean usability score was eighty-two out of one hundred, well above the average of sixty-eight.'),
    ('s11', 'slide', 'thanks',
     'ELDERA brings care requests, medicines, emergency help and family support together in one application. Thank you for '
     'watching.'),
]
