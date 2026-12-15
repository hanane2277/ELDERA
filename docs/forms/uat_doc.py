# User Acceptance Test document in the format of the FYP2 template (User Acceptance Test (UAT).pdf):
# one part per role; for each test: actions, expected results (with a screenshot), pass/fail and comment.
# The results are the real UAT results (docs/testing/UAT_RESULTS.md, 26-27 November 2026, 21 participants).
#   python uat_doc.py <out.docx>
import os, re, sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, '..', 'screenshots')
RES = open(os.path.join(HERE, '..', 'testing', 'UAT_RESULTS.md'), encoding='utf-8').read()
TASK = {m[0]: (int(m[1]), int(m[2]), int(m[3])) for m in re.findall(r'^\| ([ECFR]\d) \| (\d+) \| (\d+) \| (\d+) \|$', RES, re.M)}
GROUP = {m[0]: m[1:] for m in re.findall(r'^\| (Elderly user|Family member|Caregiver) \| (\d+) \| (\d+) \| (\d+) \(([\d.]+) %\) \| (\d+) \| (\d+) \| ([\d.]+) \|$', RES, re.M)}

PARTS = [
    ('PART 1', 'ELDERLY USER', 'Elderly user', 'This part tests the functions used by the elderly user: registration and login, the mood check, '
     'requesting a service with the AI caregiver recommendation, medicines, health readings, family links, chat, the emergency '
     'alert, the speaker buttons and rating the caregiver.', [
        ('E1', 'Register and log in', ['On the login screen tap "Create an account".', 'Choose "Elderly User", fill in the form and tap "Create Account".',
                                       'Log in with the new username and password.'],
         'The elderly home screen with the participant\'s name is displayed.', ['s1-app-register-role.png', 's1-app-elderly-home.png'], ''),
        ('E2', 'Mood check', ['On the home screen, under "How do you feel today?", tap "Good", "Okay" or "Not well".'],
         '"Thank you. Your family can see how you feel today." is displayed.', ['s2-app-elderly-home.png'], ''),
        ('E3', 'Request a service and choose a caregiver', ['Tap "Request Service".', 'Choose "Home cleaning", "Tomorrow", "Morning 9:00" and "1 hour".',
                                                           'Tap "Find a caregiver", then "Yes, send".', 'Choose a caregiver from the recommended list and tap "Send request".'],
         'The recommended caregivers are listed, best match first; the request shows "Waiting for caregiver".', ['s2-app-recommendations.png', 's2-app-request-waiting.png'], ''),
        ('E4', 'Add a medicine', ['Tap "Medication", then "Add a medicine".', 'Enter "Vitamin D", "1 capsule", choose "Evening" and tap "Save".'],
         'The medicine is shown in the list with its time.', ['s3-app-med-form.png', 's3-app-med-list.png'], ''),
        ('E5', 'Record blood pressure', ['Tap "My Health".', 'Tap "Add" next to Blood pressure, enter 125 and 80, tap "Save".'],
         'The reading 125/80 mmHg is shown as "Normal".', ['cr41-app-my-health.png', 'cr41-app-add-reading.png'], ''),
        ('E6', 'Accept a family link', ['Open the notification or "My Family".', 'Tap "Accept" on the family member\'s request.'],
         'The family member is shown in "My Family".', ['s4-app-link-request.png', 's4-app-my-family.png'], ''),
        ('E7', 'Send a message', ['Tap "Chat" and choose the family member.', 'Type (or speak) a message and tap Send.'],
         'The message is shown in the chat.', ['s3-app-chat-elderly.png'], ''),
        ('E8', 'Send and cancel an emergency alert', ['Tap "Emergency Alert".', 'Press and hold the SOS button for 3 seconds.', 'Cancel the alert because you are safe.'],
         '"SOS Alert Sent!" is displayed, then "Your alert was cancelled".', ['s3-app-sos-sent.png', 's3-app-sos-cancelled.png'], ''),
        ('E9', 'Speaker button', ['On the home screen tap the speaker button next to "Medication".'],
         'The phone reads the row aloud.', ['s1-app-elderly-home.png'], ''),
        ('R1', 'Rate the caregiver', ['Open the completed request from the notification or "My Requests".', 'Tap "Rate the caregiver", choose the stars and tap "Send rating".'],
         '"Thank you for your rating" is displayed.', ['s2-app-rating.png', 's2-app-rated.png'], 'Done by elderly users and family members together (15 participants).'),
    ]),
    ('PART 2', 'FAMILY MEMBER', 'Family member', 'This part tests the functions used by the family member: registration, linking to an elderly '
     'relative, the family dashboard and wellbeing score, the emergency alert and chat.', [
        ('F1', 'Register', ['Tap "Create an account", choose "Family Member", fill in the form and tap "Create Account".', 'Log in.'],
         'The family home screen is displayed.', ['s4-app-family-home-empty.png'], ''),
        ('F2', 'Link to the elderly relative', ['Tap "Link Elderly".', 'Enter the relative\'s username or phone number and the relationship, tap "Link now".'],
         '"Waiting for their answer" is displayed.', ['s4-app-link-form.png', 's4-app-link-waiting.png'], ''),
        ('F3', 'Relative\'s page', ['After the relative accepts, open the relative from the home screen.', 'Read how they feel today and "Medicines today".'],
         'The participant reads the mood and the medicines of today.', ['s4-app-family-dashboard.png'], ''),
        ('F4', 'Wellbeing score', ['On the relative\'s page find "Wellbeing".', 'Say why the score is that number.'],
         'The participant names at least one reason shown under the score.', ['cr39-app-wellbeing.png'], 'The task with the most hints in this group (3 of 8).'),
        ('F5', 'Emergency alert', ['When the alert arrives (E8), open the red banner or the notification.', 'Find where the relative is.'],
         'The alert page is opened and the address is read.', ['s3-app-sos-banner-family.png', 's3-app-sos-alert.png'], ''),
        ('F6', 'Reply to a message', ['Tap "Chat", open the relative\'s conversation and send a reply.'],
         'The message is sent and shown in the chat.', ['s3-app-chat-family.png'], ''),
    ]),
    ('PART 3', 'CAREGIVER', 'Caregiver', 'This part tests the functions used by the caregiver: registration and availability, answering a '
     'request, starting and completing the service, and viewing the medicines of the person cared for.', [
        ('C1', 'Register and turn on availability', ['Register as "Caregiver" (the administrator approves the account).', 'Log in, open "Availability" and turn it On.'],
         '"You are available" is displayed.', ['s1-app-caregiver-pending.png', 's2-app-availability.png'], ''),
        ('C2', 'Accept a request', ['Open "New Requests" and the request from the elderly participant (E3).', 'Tap "Accept", then confirm.'],
         'The request shows "Caregiver confirmed".', ['s2-app-caregiver-offer-detail.png', 's2-app-accepted.png'], ''),
        ('C3', 'Start and complete the service', ['Open the request in "My Schedule", tap "Start service" and confirm.', 'Tap "Complete service" and confirm.'],
         'The request status is "Completed".', ['s2-app-in-progress.png', 's2-app-completed.png'], ''),
        ('C4', 'Medicines of the person cared for', ['Open the elderly user from the request.', 'Open their medicines.'],
         'The medicine list is opened.', ['s3-app-caregiver-meds.png'], ''),
    ]),
]

d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2)
d.styles['Normal'].font.name = 'Times New Roman'; d.styles['Normal'].font.size = Pt(11)
fig = {}


def bold_par(text, size=12, center=False):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.size = Pt(size)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\n\nUSER ACCEPTANCE TEST (UAT)\n'); r.bold = True; r.font.size = Pt(20)
p.add_run('ELDERA (Smart Elderly Care System Using AI)\n\n').font.size = Pt(14)
p.add_run('Hanane Mohsen Molla Mirzaie (QIU231SECJ005)\nSupervisor: Mr. Sasan Sarbast\nFaculty of Computing, Universiti Teknologi Malaysia\n')
bold_par('Test information')
t = d.add_table(rows=0, cols=2); t.style = 'Table Grid'
tot = re.search(r'(\d+) tasks: \*\*(\d+) done without help \(([\d.]+) %\)\*\*, (\d+) with a hint, (\d+) not done', RES).groups()
sus = re.search(r'Mean \*\*([\d.]+)\*\*, median ([\d.]+)', RES).groups()
for a, b in [('Application', 'ELDERA 1.0.4, Android (participants\' own phones), online server'),
             ('Date', '26 and 27 November 2026'),
             ('Participants', '21: 7 elderly users, 8 family members, 6 caregivers (names are not kept; codes P1 to P21)'),
             ('Method', 'Each participant did the tasks of their role without explanation; the observer recorded S (done without help), '
                        'H (done with a hint) or F (not done). Afterwards the participant filled in the SUS questionnaire and four ELDERA questions.'),
             ('Pass / Fail rule', 'A test passes when every participant who tried it completed it (S or H). The number done without help is given.'),
             ('Result', f'{tot[0]} tasks: {tot[1]} done without help ({tot[2]} %), {tot[3]} with a hint, {tot[4]} not done. '
                        f'Mean SUS {sus[0]} (median {sus[1]}). Acceptance criteria (80 % without help, SUS of at least 68): met.')]:
    c = t.add_row().cells; c[0].text = a; c[1].text = b; c[0].paragraphs[0].runs[0].bold = True
    c[0].width = Cm(3.5); c[1].width = Cm(13.5)

for part, title, group, desc, tests in PARTS:
    d.add_page_break()
    bold_par(f'{part}\n{title}', 14)
    g = GROUP[group]
    d.add_paragraph(desc)
    d.add_paragraph(f'Performed by: {g[0]} {group.lower()}s ({g[1]} tasks: {g[2]} without help ({g[3]} %), {g[4]} with a hint, {g[5]} not done; mean SUS {g[6]}).')
    for code, name, actions, expected, shots, comment in tests:
        s_, h_, f_ = TASK[code]; n = s_ + h_ + f_
        hp = bold_par(f'{code}  {name}', 12); hp.paragraph_format.keep_with_next = True; hp.paragraph_format.page_break_before = code not in ('E1', 'F1', 'C1')
        # screenshots of this test
        shots = [x for x in shots if os.path.exists(os.path.join(S, x))]
        if shots:
            st = d.add_table(rows=2, cols=len(shots))
            for k, x in enumerate(shots):
                c = st.rows[0].cells[k]; pp = c.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pp.add_run().add_picture(os.path.join(S, x), width=Cm(4.3))
                label = f'Figure {code} ({chr(97 + k)})'
                cp = st.rows[1].cells[k].paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cr = cp.add_run(label); cr.italic = True; cr.font.size = Pt(9)
        tt = d.add_table(rows=2, cols=5); tt.style = 'Table Grid'
        for c, x in zip(tt.rows[0].cells, ['No', 'Actions', 'Expected Results', 'Pass / Fail', 'Comment']):
            c.text = x; c.paragraphs[0].runs[0].bold = True
        c = tt.rows[1].cells
        c[0].text = code
        c[1].text = '\n'.join(f'{i}. {a}' for i, a in enumerate(actions, 1))
        figs = ', '.join(f'Figure {code} ({chr(97 + k)})' for k in range(len(shots)))
        c[2].text = expected + (f' ({figs})' if figs else '')
        c[3].text = ('Pass' if f_ == 0 else 'Fail') + f'\n{s_} of {n} without help, {h_} with a hint'
        c[4].text = comment or ('All participants completed it without help.' if h_ == 0 else f'{h_} participant(s) needed a hint.')
        for row in tt.rows:
            for cell, w in zip(row.cells, (Cm(1.2), Cm(6.2), Cm(4.4), Cm(2.6), Cm(3.0))):
                cell.width = w
                for pp in cell.paragraphs:
                    for r in pp.runs:
                        r.font.size = Pt(10)
        d.add_paragraph()

d.add_page_break()
bold_par('PART 4\nADMINISTRATOR', 14)
d.add_paragraph('No administrator took part in the user acceptance test. The administrator functions (approving and rejecting '
                'caregivers, managing users and following service requests) were tested in the functional and black-box tests '
                'of the STD Version 2.0; this is stated as a limitation in Chapters 5 and 6 of the thesis.')
bold_par('Questionnaire results', 12)
t = d.add_table(rows=1, cols=2); t.style = 'Table Grid'
t.rows[0].cells[0].text = 'ELDERA question (1 = strongly disagree, 5 = strongly agree)'; t.rows[0].cells[1].text = 'Mean'
for q_, m in re.findall(r'^\| (B\d [^|]+) \| ([\d.]+) \|$', RES, re.M):
    c = t.add_row().cells; c[0].text = q_.strip(); c[1].text = m
d.add_paragraph()
d.add_paragraph(f'System Usability Scale: mean {sus[0]}, median {sus[1]}. One caregiver gave a SUS score of 0 by choosing the most '
                'negative answer to every question, although the same participant completed every task without help; this is why '
                'the median is also reported.')
bold_par('Acceptance', 12)
d.add_paragraph('Both acceptance criteria of the UAT plan were met, every task was completed by every participant who tried it, '
                'and the application was accepted.')
t = d.add_table(rows=2, cols=3); t.style = 'Table Grid'
for c, x in zip(t.rows[0].cells, ['Tested and prepared by', 'Supervisor', 'Date']):
    c.text = x
t.rows[1].cells[0].text = '\n\nHanane Mohsen Molla Mirzaie'; t.rows[1].cells[1].text = '\n\nMr. Sasan Sarbast'; t.rows[1].cells[2].text = '\n\n'
d.save(sys.argv[1]); print('saved')
