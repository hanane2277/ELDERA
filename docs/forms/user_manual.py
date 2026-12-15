# ELDERA user manual (for the PSM 2 submission checklist: "Manual - user manual and ReadMe").
#   python user_manual.py <out.docx>
import os, sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'screenshots')
d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
d.styles['Normal'].font.name = 'Calibri'; d.styles['Normal'].font.size = Pt(11)
GREEN = RGBColor(0x30, 0x47, 0x11)
fig = [0]


def h(text, level=1):
    p = d.add_heading(text, level)
    for r in p.runs:
        r.font.color.rgb = GREEN
    return p


def para(text):
    return d.add_paragraph(text)


def steps(items):
    # numbered from 1 in every list
    for i, t in enumerate(items, 1):
        p = d.add_paragraph(f'{i}.\t{t}')
        p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_after = Pt(3)


def bullets(items):
    for t in items:
        d.add_paragraph(t, style='List Bullet')


def shots(files, caption):
    # up to three phone screenshots side by side, with one caption
    files = [f for f in files if os.path.exists(os.path.join(S, f))]
    if not files:
        return
    t = d.add_table(rows=1, cols=len(files))
    for c, f in zip(t.rows[0].cells, files):
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(os.path.join(S, f), width=Cm(4.6 if len(files) > 1 else 5.5))
    fig[0] += 1
    p = d.add_paragraph(f'Figure {fig[0]}: {caption}'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True; p.runs[0].font.size = Pt(9.5)


# ---------------------------------------------------------------- cover
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('\n\n\nELDERA').bold = True; p.runs[0].font.size = Pt(36); p.runs[0].font.color.rgb = GREEN
p = d.add_paragraph('Smart Elderly Care System Using AI'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].font.size = Pt(18)
p = d.add_paragraph('USER MANUAL'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].bold = True; p.runs[0].font.size = Pt(22)
p = d.add_paragraph('\nVersion 1.0.4  |  December 2026\n\nHanane Mohsen Molla Mirzaie (QIU231SECJ005)\nSupervisor: Mr. Sasan Sarbast\n'
                    'Faculty of Computing, Universiti Teknologi Malaysia')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
d.add_page_break()

# ---------------------------------------------------------------- 1
h('1. Introduction')
para('ELDERA is an Android application that brings elderly care into one place. Elderly users can ask for a caregiver, '
     'get medicine reminders, record their blood pressure and sugar, chat, and send an emergency (SOS) alert. Family members '
     'follow their relative from a dashboard and receive alerts. Caregivers receive and complete service requests, and the '
     'administrator approves caregivers and manages the system. A rule-based AI recommends the best caregivers for each request.')
para('The application has four roles. After logging in, each user sees only the screens of their own role:')
t = d.add_table(rows=1, cols=2); t.style = 'Light Grid Accent 3'
t.rows[0].cells[0].text = 'Role'; t.rows[0].cells[1].text = 'Main functions'
for r, f in [('Elderly user', 'Request services and companionship, AI caregiver recommendation, medicines, My Health, chat, SOS, mood check, accept family links'),
             ('Family member', 'Link to a relative, family dashboard (mood, wellbeing, medicines, health readings, requests), SOS alerts, chat'),
             ('Caregiver', 'Availability, new requests, accept / decline, start and complete a service, chat, medicines of the person cared for'),
             ('Administrator', 'Approve or reject caregivers, manage users, follow all service requests')]:
    c = t.add_row().cells; c[0].text = r; c[1].text = f
para('')
para('Accessibility: most screens have a speaker button that reads the text aloud, forms and chat accept speech instead of '
     'typing, and the text and buttons are large with strong contrast.')

# ---------------------------------------------------------------- 2
h('2. Installation and Requirements')
bullets(['An Android phone with Android 8.0 or later and an internet connection.',
         'For SOS text messages without internet: a SIM card with SMS service.',
         'Allow the permissions the app asks for: notifications (reminders and alerts), location (SOS and caregiver distance), '
         'microphone (speaking instead of typing) and SMS (offline SOS).'])
steps(['Copy the file ELDERA-1.0.4.apk to the phone.',
       'Open it and allow installation from this source if Android asks.',
       'Tap Install, then Open.'])
para('The application connects to the online ELDERA server by default. (For running your own server, see README.txt.)')

# ---------------------------------------------------------------- 3
h('3. Getting Started')
h('3.1 Create an account', 2)
steps(['On the login screen, tap Create an account.',
       'Choose who you are: Elderly User, Caregiver or Family Member.',
       'Fill in your name, username, email, phone number and address (caregivers also enter their years of experience and '
       'specialization) and a password of at least 8 characters with a letter and a number.',
       'Tap Create Account. Elderly users and family members can log in at once. A caregiver account must first be approved '
       'by the administrator.'])
shots(['s1-app-register-role.png', 's1-app-register-form.png', 's1-app-register-success.png'], 'Choosing the role, the registration form and the confirmation')
h('3.2 Log in and forgotten password', 2)
steps(['Enter your email, phone number or username and your password, and tap Log In.',
       'If you forgot your password, tap Forgot your password?, enter your email and follow the code sent to you to choose a new password.'])
shots(['s1-app-login.png', 's1-app-forgot-1.png', 's1-app-forgot-2.png'], 'Login and password reset')
h('3.3 Profile', 2)
para('Tap the person icon at the top right of the home screen to see your profile, edit it, change your password or log out.')
shots(['s1-app-profile.png', 's1-app-edit-profile.png', 's1-app-change-password.png'], 'Profile, Edit Profile and Change Password')

# ---------------------------------------------------------------- 4
h('4. Elderly User')
h('4.1 Home screen and mood check', 2)
para('The home screen shows the Emergency Alert button, the daily question "How do you feel today?" and the quick actions. '
     'Tap Good, Okay or Not well; your family sees your answer and it is used in the wellbeing check. The bell shows your '
     'notifications.')
shots(['s1-app-elderly-home.png', 's3-app-notifications.png'], 'Elderly home screen and notifications')
h('4.2 Request a service and choose a caregiver', 2)
steps(['Tap Request Service (or Companionship for someone to keep you company).',
       'Choose what you need, the day, the time and how long, check the address and add a note if you like.',
       'Tap Find a caregiver, check the summary and tap Yes, send.',
       'The AI shows the caregivers who are approved and free at that time, best match first, with their distance, rating and '
       'experience. Tap Listen to hear about a caregiver, then Choose to send the request.',
       'Follow the request in My Requests. If the caregiver cannot come, the request is sent to the next best caregiver.'])
shots(['s2-app-request-form.png', 's2-app-summary.png', 's2-app-recommendations.png'], 'Request form, summary and AI recommendation')
shots(['s2-app-my-requests.png', 's2-app-in-progress.png', 's2-app-rating.png'], 'My Requests, a service in progress and rating the caregiver')
para('When the service is completed, open it from the notification or My Requests and tap Rate the caregiver (1 to 5 stars '
     'and an optional comment). Ratings are used in later recommendations. A request that has not started can be cancelled.')
h('4.3 Medicines', 2)
steps(['Tap Medication, then Add a medicine.',
       'Enter the name, the amount and how to take it, choose the times (Morning, Noon, Evening, Night or another time) and tap Save.',
       'At each time the phone shows a reminder, even without internet. Tap Taken; if a dose is missed, your family is told.'])
shots(['s3-app-med-form.png', 's3-app-med-notification.png', 's3-app-med-list.png'], 'Adding a medicine, the reminder and the medicine list')
h('4.4 My Health: blood pressure and sugar', 2)
para('Tap My Health, then Add next to Blood pressure or Blood sugar after you measure. The chart shows the last 30 days; '
     'readings out of the normal range are marked, and your family can see them.')
shots(['cr41-app-my-health.png', 'cr41-app-add-reading.png', 'cr41-app-chart.png'], 'My Health, adding a reading and the chart')
h('4.5 Chat', 2)
para('Tap Chat and choose your family member or your caregiver. Type, or tap the microphone and speak; tap the speaker next '
     'to a message to hear it.')
shots(['s3-app-chat-contacts.png', 's3-app-chat-elderly.png'], 'Chat contacts and a conversation')
h('4.6 Emergency SOS', 2)
steps(['Tap Emergency Alert, then press and hold the SOS button for 3 seconds.',
       'Your family members are alerted at once with your location. If there is no internet, the app sends a text message '
       'with your location to your emergency contact.',
       'If you are safe, you can cancel the alert.'])
shots(['s3-app-sos-confirm.png', 's3-app-sos-sent.png', 'cr40-app-offline-sms.png'], 'SOS button, alert sent, and the text message without internet')
para('Note: if there is neither internet nor mobile network, no alert can leave the phone; call for help in another way.')
h('4.7 Family links', 2)
para('When a family member asks to follow your care, open My Family and accept (or decline) the request. You can remove a '
     'link at any time.')
shots(['s4-app-link-request.png', 's4-app-my-family.png'], 'A link request and My Family')

# ---------------------------------------------------------------- 5
h('5. Family Member')
steps(['Tap Link Elderly and enter your relative\'s username or phone number and your relationship. Your relative accepts the request.',
       'Open your relative from the home screen: you see how they feel today, their wellbeing score and its reasons, their '
       'medicines today, health readings and requests. You can also add medicines for them.',
       'When an SOS arrives, a red banner and a notification appear. Open it to see where your relative is, call them or the '
       'emergency contact, and tap Mark as handled when they are safe.',
       'Use Chat to talk with your relative.'])
shots(['s4-app-link-form.png', 's4-app-family-dashboard.png', 'cr39-app-wellbeing.png'], 'Linking a relative, the family dashboard and the wellbeing score')
shots(['s3-app-sos-banner-family.png', 's3-app-sos-alert.png', 's3-app-sos-handled.png'], 'SOS alert for the family and marking it as handled')
para('The wellbeing score (0 to 100) is an early warning built from mood answers, missed medicines, SOS alerts, app use '
     'and health readings. It is not a medical diagnosis.')

# ---------------------------------------------------------------- 6
h('6. Caregiver')
steps(['After registering, wait until the administrator approves your account.',
       'Open Availability and turn it On. Elderly users within 10 km can then choose you; your location is used only to find requests near you.',
       'New Requests shows the requests sent to you with the time, address, distance and note. Tap one and Accept or Decline before the answer time.',
       'When you arrive, open the request in My Schedule and tap Start service; when you finish, tap Complete service.',
       'You can chat with the elderly user and see their medicines.'])
shots(['s1-app-caregiver-home.png', 's2-app-availability.png', 's2-app-caregiver-offers.png'], 'Caregiver home, availability and new requests')
shots(['s2-app-caregiver-offer-detail.png', 's2-app-accepted.png', 's3-app-caregiver-meds.png'], 'Request details, an accepted request and the medicines of the person cared for')

# ---------------------------------------------------------------- 7
h('7. Administrator')
para('Administrator accounts are created in the database by the developer; administrators only log in.')
steps(['Users: search and filter all users, open a user to see details, edit, deactivate or activate them.',
       'Pending: open a new caregiver, check their details and tap Approve Caregiver or Reject Caregiver.',
       'Requests: follow every service request and its status, and open a request to see its history.'])
shots(['s1-app-admin-users.png', 's1-app-admin-pending.png', 's4-app-admin-requests.png'], 'Users, pending caregivers and service requests')

# ---------------------------------------------------------------- 8
h('8. Troubleshooting')
t = d.add_table(rows=1, cols=2); t.style = 'Light Grid Accent 3'
t.rows[0].cells[0].text = 'Problem'; t.rows[0].cells[1].text = 'What to do'
for a, b in [('"Cannot reach the server"', 'Check the internet connection and try again.'),
             ('No medicine reminders', 'Allow notifications for ELDERA and do not put the app in battery-saving restriction.'),
             ('Caregiver cannot receive requests', 'The account is waiting for the administrator\'s approval, or Available is off.'),
             ('No caregivers recommended', 'No approved caregiver is free at that time; choose another time.'),
             ('Forgot password', 'Use Forgot your password? on the login screen.'),
             ('SOS without internet', 'Allow the SMS permission and check that the emergency contact number is in your profile.')]:
    c = t.add_row().cells; c[0].text = a; c[1].text = b
d.save(sys.argv[1]); print('saved, figures:', fig[0])
