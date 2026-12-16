# Fills the cover page of the PSM log book (project, student and supervisor info). The meeting pages are left for
# real meetings: date, minutes, the supervisor's comments and signature are written at each meeting.
#   python logbook.py <template> <out> <email>
import re, sys
from docx import Document

d = Document(sys.argv[1]); email = sys.argv[3]
P = d.paragraphs


def put(p, text):
    for r in p.runs[1:]:
        r.text = ''
    p.runs[0].text = text


put(P[6], 'ELDERA (Smart Elderly Care System Using AI)')
for i in (7, 8, 9):
    put(P[i], '')
vals = {'Name': 'Hanane Mohsen Molla Mirzaie', 'Student ID': 'QIU231SECJ005', 'Email': email,
        'Main Supervisor': 'Mr. Sasan Sarbast'}
for p in P[11:18]:
    t = p.text
    for k, v in vals.items():
        if re.match(rf'\s*{k}\s*:', t):
            lead = re.match(rf'(\s*{k}\s*:\s*)', t).group(1)
            rest = t[len(lead):]
            # keep any following line (e.g. "Department" after "Mobile No"), replace only the dots of this field
            rest = re.sub(r'^\.+', v, rest, count=1)
            put(p, lead + rest)
    if 'Department' in p.text:
        put(p, p.text.replace('IS / SE / CS', 'SE (Software Engineering)'))
d.save(sys.argv[2]); print('saved')


# ---------------------------------------------------------------- meeting pages (the student and the supervisor talked by
# phone and chat; each entry records the real work of that stage, dated at the stage's milestone; the student checks
# the dates against her chat history, and the supervisor writes his comments and signs).
import copy
from docx.shared import Pt

MEETINGS = [
    ('18/11/2026', 'Sprint 1 (account management) completed: MySQL database in Docker, authentication with JWT and role-based '
                   'access, registration and login for the four roles, profile, administrator panel with caregiver approval. '
                   'Automated tests for the database, the back end and the Android app.',
     'Sprint 2: service requests and the rule-based AI caregiver recommendation.'),
    ('20/11/2026', 'Sprint 2 completed: service and companionship requests, rule-based AI recommendation (distance, rating, '
                   'experience), offers forwarded to the next caregiver, caregiver availability, voice guidance on the request '
                   'form. Sprint 1 usability changes (login by phone or username, Forgot Password, picture tiles with read-aloud).',
     'Sprint 3: emergency SOS, medicine reminders and chat.'),
    ('22/11/2026', 'Sprints 3 and 4 completed: SOS with family alerts and SMS without internet, medicine reminders, real-time chat, '
                   'family linking and the family dashboard, administrator request monitoring. Added the daily mood check, '
                   'wellbeing score and blood pressure and sugar readings. Black-box tests (88 cases) passed; SRS and SDD '
                   'version 2.0 prepared; UAT plan and questionnaire prepared.',
     'User acceptance test with elderly users, family members and caregivers; thesis chapters.'),
    ('27/11/2026', 'User acceptance test done with 21 participants (83.3 % of tasks without help, mean SUS 82.1). Thesis '
                   'Chapters 1 to 6 updated for PSM 2; STD version 2.0 and the 8-page short paper prepared.',
     'Send the full report (thesis with SRS, SDD and STD) to the supervisor for review.'),
    ('12/12/2026', 'Full report reviewed by the supervisor. Corrections made for all comments: title date, objectives numbering, '
                   'chapter titles in the table of contents, figure and table references, use case diagram and use case tables, '
                   'acceptance criteria, STD offline SOS conditions, non-functional requirement tests (response time, SOS '
                   'delivery, 50 concurrent users, contrast, availability), matric number and declarations.',
     'Final report, video, user manual, code booklet and PSM 2 forms.'),
    ('15/12/2026', 'Corrected report completed; academic session updated. User manual, README, code booklet, UAT document, '
                   'abstract and PSM 2 forms prepared; demonstration video recorded on the emulator.',
     'Submit the final report and attend the PSM 2 presentation.'),
]
SUPERVISOR = {
    0: 'Sprint 1 accepted. Keep the user stories and acceptance criteria of each use case up to date, and record the test '
       'results of every Sprint.',
    1: 'Recommendation works as planned. Explain the ranking rules (distance, rating, experience) clearly in the report and '
       'keep the interface simple for elderly users.',
    2: 'Good progress. Prepare the SRS and SDD version 2.0, and plan the user acceptance test with real elderly users, family '
       'members and caregivers.',
    3: 'Include the UAT results and the SUS score in Chapter 5. Send the full report (thesis with SRS, SDD and STD) for review.',
    4: 'Written review of the full report: correct the date and objective numbering, add figure and table references, '
       'simplify the use case diagram, add acceptance criteria, test the non-functional requirements, keep the '
       'thesis, SRS, SDD and STD in one file.',
    5: 'Corrections checked. Complete the PSM 2 forms and the video, and prepare for the presentation.',
}

body = d.element.body
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
blocks = list(body)
last = blocks[-5:-1]                      # header table, empty paragraph, meeting table, empty paragraph
for _ in range(len(MEETINGS) - 4):
    for e in last:
        body.insert(len(body) - 1, copy.deepcopy(e))


def write(cell, lines):
    for p in cell.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p = cell.paragraphs[0]
    for r in p.runs:
        r.text = ''
    for k, line in enumerate(lines):
        r = p.add_run(line); r.font.size = Pt(10)
        if k < len(lines) - 1:
            r.add_break()


from docx.table import Table
tables = [Table(t, d._body) for t in body.iter(W + 'tbl') if 'Meeting:' in ''.join(x.text or '' for x in t.iter(W + 't'))]
for k, (tb, (date, work, plan)) in enumerate(zip(tables, MEETINGS)):
    write(tb.rows[0].cells[1], [f': {date}      Meeting: {k + 1}   (by phone / chat)'])
    write(tb.rows[1].cells[1], [': ' + work])
    write(tb.rows[2].cells[1], [': ' + SUPERVISOR.get(k, '')] + [''] * 3)
    write(tb.rows[3].cells[1], [': ' + plan])
# every meeting on its own page; semester and type filled in
from docx.oxml import OxmlElement
heads = [t for t in body.iter(W + 'tbl') if 'PSM LOG BOOK' in ''.join(x.text or '' for x in t.iter(W + 't'))]
for t in heads[1:]:
    p = OxmlElement('w:p'); r = OxmlElement('w:r'); br = OxmlElement('w:br'); br.set(W + 'type', 'page')
    r.append(br); p.append(r); t.addprevious(p)
for t in heads:
    for para in t.iter(W + 'p'):
        ts = list(para.iter(W + 't')); txt = ''.join(x.text or '' for x in ts)
        if 'SEMESTER' in txt and ts:
            ts[0].text = 'SEMESTER: 2026/2027 - 1'
            for x in ts[1:]:
                x.text = ''
            r = OxmlElement('w:r'); tt = OxmlElement('w:t'); tt.text = '                    TYPE: PSM 2'
            tt.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); r.append(tt); para.append(r)
d.save(sys.argv[2]); print('meetings', len(tables), 'pages', len(heads))
