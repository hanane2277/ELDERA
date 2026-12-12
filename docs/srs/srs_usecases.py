# Use case descriptions for SRS Version 2.0.
# Unchanged use cases are read word for word from the PSM 1 SRS (fyp1.table), so nothing is retyped.
# Changed and new ones are written here. 'cr' lists the change requests from CHANGES.md behind each change.
from fyp1 import table as fyp1_table

# Paragraph numbers of the PSM 1 use case tables and their pictures (sequence, activity) in the PSM 1 document.
PSM1 = {
    'UC001': (1258, 'image18.jpeg', 'image37.jpeg'), 'UC002': (1284, 'image18.jpeg', 'image38.jpeg'),
    'UC003': (1305, 'image19.jpeg', 'image39.jpeg'), 'UC004': (1326, 'image20.jpeg', 'image40.jpeg'),
    'UC005': (1347, 'image21.jpeg', 'image41.jpeg'), 'UC006': (1361, 'image22.jpeg', 'image42.jpeg'),
    'UC007': (1379, 'image23.jpeg', 'image43.jpeg'), 'UC008': (1396, 'image24.jpeg', 'image44.jpeg'),
    'UC009': (1414, 'image25.jpeg', 'image45.jpeg'), 'UC010': (1425, 'image26.jpeg', 'image46.jpeg'),
    'UC011': (1449, 'image27.jpeg', 'image47.jpeg'), 'UC012': (1460, 'image28.jpeg', 'image48.jpeg'),
    'UC013': (1477, 'image29.jpeg', 'image49.jpeg'), 'UC014': (1488, 'image30.jpeg', 'image50.jpeg'),
    'UC015': (1497, 'image31.jpeg', 'image51.jpeg'), 'UC016': (1524, 'image32.jpeg', 'image52.jpeg'),
    'UC017': (1542, 'image33.jpeg', 'image53.jpeg'), 'UC018': (1553, 'image34.jpeg', 'image54.jpeg'),
    'UC019': (1567, 'image35.jpeg', 'image55.jpeg'), 'UC020': (1579, 'image36.jpeg', 'image56.jpeg'),
}


def from_psm1(uc_id, actors, add_af=(), add_ef=(), replace=None):
    """Use case taken word for word from the PSM 1 table; optional extra AF/EF lines."""
    rows = fyp1_table(PSM1[uc_id][0])
    cell = lambda r: [x for x in rows[r][1] if x]
    acc = cell(3)
    pre = next(x for x in acc if x.startswith('Precondition')).split(':', 1)[1].strip()
    post = next(x for x in acc if x.startswith('Postcondition')).split(':', 1)[1].strip()
    uc = {'id': uc_id, 'name': cell(1)[0], 'actors': actors, 'story': ' '.join(cell(2)), 'pre': pre, 'post': post,
          'nf': [l.split('. ', 1)[1] for l in cell(4)],
          'af': [l.split('. ', 1)[1] for l in cell(5)] + list(add_af),
          'ef': [l.split('. ', 1)[1] for l in cell(6)] + list(add_ef)}
    if replace: uc.update(replace)
    return uc


def diagrams(uc_id, sd_new=False, ad_new=False):
    """Picture sources: the PSM 1 picture name (kept) or the path of the redrawn diagram."""
    _, sd, ad = PSM1.get(uc_id, (None, None, None))
    key = uc_id.lower()
    return (f'png/{key}_sd.png' if sd_new or not sd else sd, f'png/{key}_ad.png' if ad_new or not ad else ad)


USE_CASES = {}

USE_CASES['UC001'] = dict(
    id='UC001', name='Register', actors='Elderly User, Caregiver, Family Member', cr='CR-10, CR-25, CR-27',
    story='As a new user, I want to register an account in the system, So that I can create a profile and access the application.',
    pre='The user has the application installed on an Android device and does not yet have an account.',
    post='A new user account is successfully created in the system. A caregiver account waits for the administrator\'s approval (UC019).',
    nf=['The user opens the application and selects Register.',
        'The user chooses a role: Elderly User, Caregiver or Family Member.',
        'The system displays the registration form for the chosen role.',
        'The user enters name, username, email, phone number, home address, password and confirm password, and the fields of the role (elderly user: medical notes and emergency contact; caregiver: years of experience and specialization).',
        'The system validates the input.',
        'The system creates a new account and stores the user\'s details in the database.',
        'The user is redirected to the Login screen.'],
    af=['If the entered email, username or phone number already exists or required fields are missing, the system displays an error message under the field and prompts the user to correct the input.'],
    ef=['If the system loses connection to the database during account creation, the registration process fails and the system displays an error message asking the user to try again later.'])

USE_CASES['UC002'] = dict(
    id='UC002', name='Login', actors='Elderly User, Caregiver, Family Member, Administrator', cr='CR-10, CR-16, CR-25',
    story='As a registered user, I want to log into the system with my credentials, So that I can securely access my role-specific dashboard.',
    pre='The user has a registered account in the system.',
    post='The user is successfully authenticated and directed to the appropriate dashboard.',
    nf=['The user opens the application and selects Login.',
        'The user enters email, phone number or username, and password.',
        'The system authenticates the credentials and generates a JWT token.',
        'The user is redirected to the role-specific dashboard.'],
    af=['If the credentials are invalid, the system displays an error message and prompts the user to re-enter the details. The same message is shown for an unknown account and a wrong password.',
        'If the account is a caregiver account that has not been approved yet, the system displays a waiting for approval screen instead of the dashboard.',
        'If the user has forgotten the password, the user selects Forgot your password? (UC028).',
        'If a valid login is already saved on the phone (valid for 7 days), the application opens the dashboard directly.'],
    ef=['If the server is unreachable due to network failure, the system displays a connection error message and prompts the user to retry once connectivity is restored.',
        'If the account has been deactivated by the administrator, the system refuses the login and displays the reason.',
        'If more than 10 login attempts are made from the same network within 15 minutes, the system blocks further attempts for a short time.'])

USE_CASES['UC003'] = dict(
    id='UC003', name='Trigger SOS', actors='Elderly User (sends); Caregiver, Family Member (receive)', cr='CR-06, CR-30, CR-36, CR-40',
    story='As an elderly user, I want to trigger an SOS alert, So that my caregivers and family members are notified immediately in an emergency.',
    pre='The elderly user is logged in.',
    post='The SOS alert is successfully sent and recorded in the system. Without internet, an SMS is sent to the emergency contact instead.',
    nf=['The elderly user presses the SOS card on the dashboard.',
        'The system displays the Emergency SOS screen with the current location and the people who will be notified.',
        'The elderly user presses and holds the SOS button for 3 seconds.',
        'The system records the alert with timestamp and location.',
        'The system sends emergency notifications to the caregivers assigned to the elderly user, the available caregivers within 10 km and all approved linked family members.',
        'Caregivers and family members receive the emergency notification.',
        'The system displays the Alert Status page with the location, the time and every notified contact.'],
    af=['If no caregiver is assigned, the system sends the alert to the available caregivers within 10 km and to the linked family members.',
        'If the elderly user releases the button before 3 seconds, no alert is sent.',
        'If the elderly user is safe, the user selects Cancel Alert. The system updates the alert status to Cancelled and tells everyone who was notified.',
        'A caregiver or family member who has dealt with the emergency selects Mark as handled. The system updates the alert status to Resolved and tells the others.',
        'If an alert is already active, pressing SOS again shows the same alert and nobody is notified twice.'],
    ef=['If the internet connection is lost, the application sends a text message (SMS) with the elderly user\'s name, place and map link to the emergency contact, and displays Text message sent with a button to call the emergency contact.',
        'If no family member or caregiver can be notified, the system displays a warning message and a button to call the emergency contact.'])

USE_CASES['UC004'] = dict(
    id='UC004', name='Receive Medication Reminder', actors='Elderly User (Family Member is alerted)', cr='CR-07, CR-30',
    story='As an elderly user, I want to receive medication reminders, So that I do not miss my scheduled medications.',
    pre='The elderly user is registered in the system and has at least one medicine with reminder times (UC023).',
    post='The medication reminder is successfully sent and acknowledged by the elderly user.',
    nf=['The system checks the medication reminder schedule saved on the phone.',
        'The system detects that a reminder time has been reached (this also works without internet).',
        'The system displays a full-screen medication reminder with the medicine picture and reads it aloud.',
        'The elderly user receives the reminder.',
        'The elderly user acknowledges the reminder by selecting I took it.',
        'The system records the acknowledgement with a timestamp (sent to the server when the phone is online).',
        'The system displays the medication details to the user.'],
    af=['If the user does not acknowledge the reminder, the system resends the reminder after 15 minutes.',
        'The user may select Remind me in 15 minutes to snooze the reminder.'],
    ef=['If the user fails to acknowledge the second reminder, the system records the dose as Missed and sends an alert to the linked family members.'])

_req_af = ['If the caregiver declines the request or does not answer within 30 minutes, the system automatically offers the request to the next caregiver in the recommended list and notifies the elderly user. If every recommended caregiver declines, the request status returns to Pending and the elderly user is told that no caregiver is available.']

USE_CASES['UC005'] = dict(
    id='UC005', name='Request Service', actors='Elderly User', cr='CR-01, CR-02, CR-05, CR-28',
    story='As an elderly user, I want to request a care service, So that I can receive help with my daily needs.',
    pre='The elderly user is logged in and at least one approved caregiver is registered in the system.',
    post='The service request is successfully submitted, offered to the selected caregiver and assigned when the caregiver accepts.',
    nf=['The elderly user opens the service request form.',
        'The user enters service details including type (home cleaning, medical help, grocery help or transportation), date, time, duration, address and description. The phone\'s GPS location is added to the request.',
        'The system validates the input.',
        'The system generates a caregiver recommendation (UC007).',
        'The system displays the recommended caregivers.',
        'The elderly user selects a caregiver.',
        'The system sends the request to the selected caregiver and updates the request status to Recommended.',
        'The caregiver accepts the request.',
        'The system updates the request status to Assigned.',
        'The system notifies the elderly user of the acceptance.'],
    af=_req_af,
    ef=['If the input is invalid (for example a time less than 15 minutes from now or more than 60 days ahead), the system displays a validation error.',
        'If no caregivers are available, the system displays a no available caregivers\' message. The request stays Pending and the user can search again later.',
        'If the phone\'s location is not available, the system asks the user to turn on location.'])

USE_CASES['UC006'] = dict(
    id='UC006', name='Request Companionship', actors='Elderly User', cr='CR-01, CR-02, CR-05, CR-28',
    story='As an elderly user, I want to request companionship, So that I can reduce loneliness and social isolation.',
    pre='The elderly user is logged in and at least one approved caregiver is registered in the system.',
    post='The companionship request is successfully submitted, offered to the selected caregiver and assigned when the caregiver accepts.',
    nf=['The elderly user opens the companionship request form.',
        'The user enters companionship details including date, time, duration and preferred activity (walk together, tea and a chat, read together, play games or another activity). The phone\'s GPS location is added to the request.',
        'The system validates the input.',
        'The system generates a caregiver recommendation (UC007).',
        'The system displays the recommended caregivers.',
        'The elderly user selects a caregiver.',
        'The system sends the request to the selected caregiver and updates the request status to Recommended.',
        'The caregiver accepts the request.',
        'The system updates the request status to Assigned.',
        'The system notifies the elderly user of the acceptance.'],
    af=_req_af,
    ef=['If the input is invalid, the system displays a validation error.',
        'If no caregivers are available, the system displays a no available caregivers\' message. The request stays Pending and the user can search again later.'])

USE_CASES['UC007'] = dict(
    id='UC007', name='Recommend Caregiver', actors='Elderly User (included in UC005 and UC006)', cr='CR-04, CR-28',
    story='As an elderly user, I want to receive caregiver recommendations, So that I can choose the most suitable caregiver for my needs.',
    pre='The elderly user is logged in and has submitted a service or companionship request, and approved caregivers are registered in the system.',
    post='A ranked list of the five most suitable caregivers is displayed to the elderly user and the user selects a preferred caregiver.',
    nf=['The elderly user submits a service or companionship request.',
        'The system retrieves the list of registered and approved caregivers.',
        'The system filters caregivers that are active, available, within 10 km of the request location and not busy with another request at the same time.',
        'The system applies weighted scoring based on proximity (42.86 %), caregiver rating (35.71 %) and experience (21.43 %).',
        'The system ranks caregivers by their total weighted score (0 to 100). Equal scores are ordered by higher rating, then shorter distance.',
        'The system returns the top five ranked caregivers to the elderly user with their score, distance, rating and experience, and stores the list.',
        'The elderly user selects a preferred caregiver.'],
    af=['If no caregivers are available, the system displays a no available caregivers\' message and suggests the user to try again later. The user can select Search again while the request is Pending.'],
    ef=['If the database fails to retrieve caregivers, the system displays a server error message.'])

USE_CASES['UC008'] = dict(
    id='UC008', name='View Elderly Updates', actors='Family Member', cr='CR-31, CR-35, CR-39, CR-41',
    story='As a family member, I want to view updates about my elderly relative, So that I stay informed about their wellbeing and care activities.',
    pre='The family member is logged in and the elderly user has approved the link to their profile.',
    post='The family member successfully views the elderly user\'s activity and care status.',
    nf=['The family member opens the elderly monitoring dashboard.',
        'The system retrieves the elderly user\'s activity and care status.',
        'The system displays today\'s mood, the wellbeing score (UC026), the medicines taken today, the latest health readings, the next care visit, any active SOS alert and the updates of the last 14 days (service requests, medication doses and SOS alerts).',
        'The family member views the elderly updates.',
        'The family member selects an update for more details.',
        'The system displays detailed information.'],
    af=['If the family member does not require more details, they return to the dashboard.',
        'The family member may call or send a message to the elderly user from the dashboard.'],
    ef=['If no updates are available, the system displays a no updates available message.'])

USE_CASES['UC009'] = dict(
    id='UC009', name='Respond to Requests', actors='Caregiver', cr='CR-01, CR-02, CR-28',
    story='As a caregiver, I want to respond to assigned requests, So that elderly users know whether I accept or decline their requests.',
    pre='The caregiver is logged in, approved, and has at least one service or companionship request offered to them.',
    post='The request is either accepted and assigned to the caregiver, or declined and automatically offered to the next recommended caregiver.',
    nf=['The caregiver opens the notification or the New Requests list.',
        'The system displays pending service requests.',
        'The caregiver views the request details.',
        'The caregiver selects Accept.',
        'The system updates the request status to Assigned.',
        'The system notifies the elderly user of the acceptance.',
        'The system notifies the family member of the assignment.'],
    af=['If the caregiver declines the request, the system automatically offers the request to the next caregiver in the recommended list and notifies the elderly user.',
        'If the caregiver does not answer within 30 minutes, the offer expires and the request is offered to the next caregiver in the same way.',
        'If no recommended caregiver is left, the system updates the status back to Pending and tells the elderly user that no caregiver is available.'],
    ef=['If the system fails to update the request status, a server error message is displayed.',
        'If the request has been cancelled or is no longer offered to the caregiver, the system displays a request no longer available message.'])

USE_CASES['UC010'] = from_psm1('UC010', 'Administrator',
    add_af=['If the administrator selects Activate on a deactivated account, the system re-activates the user account.'],
    add_ef=['Administrator accounts cannot be edited or deactivated by another administrator.'])
USE_CASES['UC010']['cr'] = 'CR-10, CR-16'

USE_CASES['UC011'] = from_psm1('UC011', 'Elderly User, Caregiver, Family Member',
    add_af=['The elderly user may use quick replies (for example I am fine or Please call me), voice typing and the speaker button to hear a message.'])
USE_CASES['UC011']['cr'] = 'CR-09, CR-30'

USE_CASES['UC012'] = from_psm1('UC012', 'Elderly User')

USE_CASES['UC013'] = dict(
    id='UC013', name='Cancel Request', actors='Elderly User', cr='CR-03',
    story='As an elderly user, I want to cancel a service or companionship request that has not started yet, So that I can withdraw a request for help that I no longer need.',
    pre='The elderly user is logged in and has at least one service or companionship request that has not started yet (Pending, Recommended or Assigned).',
    post='The selected request is successfully cancelled and its status is updated to Cancelled.',
    nf=['The elderly user opens the request history screen.',
        'The system displays the list of submitted requests.',
        'The elderly user selects a request to cancel.',
        'The system displays a confirmation prompt.',
        'The elderly user confirms the cancellation.',
        'The system updates the request status to Cancelled and notifies the caregiver who was offered or assigned the request.',
        'The system displays a cancellation confirmation message.'],
    af=['If the elderly user declines the confirmation prompt, the system returns to the request list without cancelling.'],
    ef=['If the service has already started (In Progress) or is completed, the system displays a cannot cancel message.',
        'If the system fails to update the request status, a server error message is displayed.'])

USE_CASES['UC014'] = from_psm1('UC014', 'Elderly User, Caregiver, Family Member, Administrator',
    add_af=['The user may select Change Password. The system checks the current password and the password rules, then saves the new password.'],
    add_ef=['The email, username and role cannot be changed by the user; only the administrator can correct an email or username (UC010).'])
USE_CASES['UC014']['cr'] = 'CR-16, CR-25, CR-27'

USE_CASES['UC015'] = from_psm1('UC015', 'Caregiver',
    add_af=['When the caregiver turns availability on, the application also sends the phone\'s GPS location, which is used by the recommendation (UC007). If the location is not available, the system asks the caregiver to turn on location.'])
USE_CASES['UC015']['cr'] = 'CR-04, CR-05'

USE_CASES['UC016'] = from_psm1('UC016', 'Caregiver')

USE_CASES['UC017'] = from_psm1('UC017', 'Elderly User, Caregiver, Family Member, Administrator',
    add_af=['When the user taps a notification, the application opens the related screen (SOS alert, chat, medicine, request or relative\'s page).',
            'Every notification is also stored, so the user can still find it in the in-app notification list if a push notification was missed.'])
USE_CASES['UC017']['cr'] = 'CR-11, CR-30, CR-46'

USE_CASES['UC018'] = dict(
    id='UC018', name='Link to Elderly User', actors='Family Member', cr='CR-08, CR-31',
    story='As a family member, I want to link my account to an elderly user, So that I can access their updates and notifications.',
    pre='The family member is logged in and the elderly user is registered in the system.',
    post='A link request is created; the family member\'s account is linked to the elderly user\'s profile when the elderly user approves it (UC024).',
    nf=['The family member opens the link elderly user screen.',
        'The system displays the search form.',
        'The family member enters the elderly user\'s email address, phone number or username and chooses the relationship (for example Son or Daughter).',
        'The system searches for the elderly user in the database.',
        'The system creates a link request with status Pending and notifies the elderly user.',
        'The system displays a waiting for their answer message.'],
    af=['If the family member is already linked to the elderly user, or a request is already waiting, the system displays an already linked message.',
        'The family member or the elderly user may remove the link later.'],
    ef=['If the elderly user is not found, the system displays a user not found message.',
        'If the system fails to create the link, a server error message is displayed.'])

USE_CASES['UC019'] = from_psm1('UC019', 'Administrator',
    add_af=['When rejecting, the administrator may write a reason, which is sent to the caregiver with the notification.'])
USE_CASES['UC019']['cr'] = 'CR-10, CR-16'

USE_CASES['UC020'] = from_psm1('UC020', 'Administrator',
    add_af=['The administrator may also filter requests by type (service or companionship) and search by elderly user, caregiver or request number.'])
USE_CASES['UC020']['cr'] = 'CR-31'

# ------------------------------------------------------------------ new use cases (PSM 2)
USE_CASES['UC021'] = dict(
    id='UC021', name='Update Service Progress', actors='Caregiver', cr='CR-01, CR-28',
    story='As a caregiver, I want to mark when I start and finish a service, So that the elderly user and the family know the progress of the care visit.',
    pre='The caregiver is logged in and has a request with status Assigned.',
    post='The request status is updated to In Progress and then Completed, and the elderly user and the linked family members are notified.',
    nf=['The caregiver opens My Schedule.',
        'The system displays the requests assigned to the caregiver.',
        'The caregiver selects a request and selects Start Service.',
        'The system updates the request status to In Progress and notifies the elderly user and the linked family members.',
        'After the visit, the caregiver selects Complete Service.',
        'The system updates the request status to Completed and records the completion time.',
        'The system notifies the elderly user and the linked family members that the service is completed and can be rated (UC022).'],
    af=['If the caregiver does not wish to start the service yet, they return to My Schedule.'],
    ef=['If the elderly user has cancelled the request, the system displays a request was cancelled message.',
        'If the system fails to update the request status, a server error message is displayed.'])

USE_CASES['UC022'] = dict(
    id='UC022', name='Rate Caregiver', actors='Elderly User, Family Member', cr='CR-28, CR-38',
    story='As an elderly user or family member, I want to rate the caregiver after a completed service, So that good caregivers are recommended more often.',
    pre='The user is logged in, the request is Completed and has not been rated. A family member must have an approved link with the elderly user.',
    post='The rating is saved, the caregiver\'s average rating is recalculated and used by the recommendation (UC007).',
    nf=['The user opens the completed request.',
        'The system displays Rate the caregiver.',
        'The user selects 1 to 5 stars and may write a comment.',
        'The user submits the rating.',
        'The system validates and saves the rating.',
        'The system recalculates the caregiver\'s average rating.',
        'The system notifies the caregiver and displays a thank you message.'],
    af=['The user may leave without rating; rating is optional.'],
    ef=['If the service has already been rated (by the elderly user or a family member), the system displays an already rated message.',
        'If the system fails to save the rating, a server error message is displayed.'])

USE_CASES['UC023'] = dict(
    id='UC023', name='Manage Medication', actors='Elderly User, Family Member, Caregiver', cr='CR-07, CR-30',
    story='As an elderly user (or a family member or caregiver), I want to add and change medicines with their reminder times, So that the reminders ring at the right times.',
    pre='The user is logged in. A family member must have an approved link, and a caregiver must have an Assigned or In Progress request with the elderly user.',
    post='The medicine is saved with one to six daily reminder times and the reminders are scheduled on the elderly user\'s phone.',
    nf=['The user opens Medication.',
        'The system displays the medicine list and today\'s doses.',
        'The user selects Add medicine.',
        'The user enters the name, the dosage, optional instructions and the daily times (morning, midday, evening, night or another time).',
        'The system validates the input.',
        'The system saves the medicine and its schedule.',
        'The elderly user\'s phone schedules the reminders and the system displays the medicine in the list.'],
    af=['The user may edit a medicine; the times that stay keep their history.',
        'The user may remove a medicine; its reminders stop and its history is kept.'],
    ef=['If the input is invalid (for example no time or more than six times), the system displays a validation error.',
        'If the user is not allowed to manage the elderly user\'s medicines, the system displays an access denied message.'])

USE_CASES['UC024'] = dict(
    id='UC024', name='Respond to Link Request', actors='Elderly User', cr='CR-08, CR-31',
    story='As an elderly user, I want to accept or decline a family member\'s link request, So that only people I trust can follow my care.',
    pre='The elderly user is logged in and has a link request waiting (UC018).',
    post='The link is Approved or Rejected and the family member is notified.',
    nf=['The elderly user receives a notification about the link request.',
        'The elderly user opens My Family.',
        'The system displays the waiting request with the family member\'s name and relationship.',
        'The elderly user selects Yes, accept.',
        'The system updates the link status to Approved.',
        'The system notifies the family member.',
        'The system displays the family member in the list of linked family.'],
    af=['If the elderly user selects No, decline, the system updates the link status to Rejected and notifies the family member, who may send a new request later.',
        'The elderly user may remove an approved link later.'],
    ef=['If the system fails to update the link, a server error message is displayed.'])

USE_CASES['UC025'] = dict(
    id='UC025', name='Record Daily Mood', actors='Elderly User (Family Member is notified)', cr='CR-35',
    story='As an elderly user, I want to tell the app how I feel today, So that my family knows I am well, or can call me when I am not.',
    pre='The elderly user is logged in.',
    post='One mood answer is saved for today and the linked family members are notified.',
    nf=['The elderly user opens the dashboard.',
        'The system displays the question How do you feel today? with three faces: Good, Okay and Not well.',
        'The elderly user selects a face.',
        'The system saves the answer for today.',
        'The system notifies the linked family members.',
        'The system updates the wellbeing score (UC026).',
        'The system highlights the chosen face.'],
    af=['The elderly user may change the answer on the same day; the family is told about the change.',
        'If the answer is Not well, the family members receive a mood alert suggesting that they call.'],
    ef=['If the answer cannot be saved (for example without internet), the system displays an error message and shows the previous answer again.'])

USE_CASES['UC026'] = dict(
    id='UC026', name='View Wellbeing Insight', actors='Family Member (the system checks every 15 minutes)', cr='CR-39, CR-41, CR-46',
    story='As a family member, I want to see a wellbeing score with its reasons and be alerted when something seems wrong, So that I can act early even when my relative does not press SOS.',
    pre='The family member is logged in and has an approved link with the elderly user.',
    post='The family member sees the wellbeing level, the score and the reasons; alerts are sent when needed.',
    nf=['The system collects the elderly user\'s mood answers and medicine doses of the last 3 days, SOS alerts of the last 7 days, the last use of the application and the health readings of the last 3 days.',
        'The system calculates the weighted risk score from 0 to 100 (mood 30, medicines 25, SOS 15, application use 15, health readings 15).',
        'The system sets the level (Low below 30, Medium 30 to 59, High 60 and above) and writes one plain sentence for every factor that adds points.',
        'The family member opens the elderly user\'s page.',
        'The system displays the Wellbeing card with the level, the score, the reasons and a bar for each factor.'],
    af=['If the level is Medium or High, the system sends a wellbeing alert with the reasons to the approved family members, at most once a day, and again on the same day only if the level rises to High.',
        'If after 12:00 the elderly user has neither opened the application nor answered the mood question that day, the system sends a no news alert to the family members once that day.'],
    ef=['If some information is missing (for example no health readings), that factor adds no points and is shown as unknown rather than as a risk.'])

USE_CASES['UC027'] = dict(
    id='UC027', name='Record Health Reading', actors='Elderly User, Family Member, Caregiver', cr='CR-41',
    story='As an elderly user (or a family member or caregiver), I want to record blood pressure and blood sugar readings, So that changes are noticed early and the family is told when a reading is out of range.',
    pre='The user is logged in, with the same access rules as for medicines (UC023).',
    post='The reading is saved and classified as Low, Normal or High.',
    nf=['The user opens My Health.',
        'The system displays the latest readings, a 30-day chart and the list of readings.',
        'The user selects Add blood pressure or Add blood sugar.',
        'The user enters the values (top and bottom number in mmHg, or blood sugar in mg/dL with before eating, after a meal or another time) and the time of measurement.',
        'The system validates the input.',
        'The system saves the reading and classifies it.',
        'The system displays the reading with Low, Normal or High and updates the chart.'],
    af=['If the reading is out of range, the system notifies the approved family members (except the person who entered it) and the reading counts in the wellbeing score (UC026).',
        'The user may delete a reading that was entered by mistake.'],
    ef=['If the values are invalid, the system displays a validation error.',
        'If the user is not allowed to record readings for the elderly user, the system displays an access denied message.'])

USE_CASES['UC028'] = dict(
    id='UC028', name='Reset Password', actors='Elderly User, Caregiver, Family Member', cr='CR-26, CR-46',
    story='As a user who has forgotten my password, I want to reset it with a code sent to my email, So that I can log in again without help.',
    pre='The user has an active account with an email address.',
    post='The new password is saved and the code can no longer be used.',
    nf=['The user selects Forgot your password? on the Login screen.',
        'The user enters the email, phone number or username of the account.',
        'The system creates a 6-digit code that is valid for 15 minutes, stores only its hash, and emails the code to the user.',
        'The system displays a message that a code was sent if the account exists.',
        'The user enters the code, the new password and confirm password.',
        'The system checks the code and the password rules.',
        'The system saves the new password and marks the code as used.',
        'The user returns to the Login screen with the message Your password has been changed.'],
    af=['The user may ask for a new code; the older code is cancelled.'],
    ef=['If the code is wrong or has expired, the system displays an error message. After 5 wrong attempts the code is refused.',
        'If more than 5 codes are requested for the account within one hour, the system asks the user to try again later.',
        'If the email cannot be sent, the system displays an error message asking the user to try again later.'])

# Acceptance criteria (supervisor's review): verifiable conditions, traced to the STD test cases
from srs_acceptance import AC as _AC  # noqa: E402
for _u, _uc in USE_CASES.items():
    _uc['ac'] = _AC[_u]

# Diagrams: which use cases keep their PSM 1 pictures and which are redrawn for Version 2.0.
REDRAW_SD = {'UC001', 'UC002', 'UC003', 'UC004', 'UC005', 'UC006', 'UC007', 'UC008', 'UC009', 'UC013', 'UC018'}
REDRAW_AD = {'UC001', 'UC002', 'UC003', 'UC004', 'UC005', 'UC006', 'UC007', 'UC008', 'UC009', 'UC018'}


def pictures(uc_id):
    return diagrams(uc_id, uc_id in REDRAW_SD, uc_id in REDRAW_AD)


# Modules of Section 3.2 (same module names as Table 2.1 of the PSM 1 SRS, plus the Wellbeing and Health Module).
MODULES = [
    ('User Authentication Module', 'registration, login and password reset for every user role', ['UC001', 'UC002', 'UC028']),
    ('Profile Management Module', 'viewing and updating the personal profile and the password', ['UC014']),
    ('Service Request Module', 'service and companionship requests from the elderly user, their status, cancellation and rating', ['UC005', 'UC006', 'UC012', 'UC013', 'UC022']),
    ('AI Recommendation Module', 'the rule-based ranking of the most suitable caregivers for a request', ['UC007']),
    ('Caregiver Management Module', 'the caregiver\'s availability, offers, schedule and service progress', ['UC015', 'UC009', 'UC016', 'UC021']),
    ('Emergency Module', 'the SOS alert, with the offline text message fallback', ['UC003']),
    ('Medication Module', 'the medicine list with its daily times and the reminders on the phone', ['UC023', 'UC004']),
    ('Communication Module', 'the real-time chat between the elderly user, family members and caregivers', ['UC011']),
    ('Notification Module', 'push and in-app notifications for every role', ['UC017']),
    ('Family Monitoring Module', 'linking a family member with an elderly user and the family dashboard', ['UC018', 'UC024', 'UC008']),
    ('Wellbeing and Health Module', 'the daily mood check-in, health readings and the AI wellbeing insight with its alerts', ['UC025', 'UC027', 'UC026']),
    ('Admin Module', 'user management, caregiver approval and request monitoring', ['UC010', 'UC019', 'UC020']),
]
