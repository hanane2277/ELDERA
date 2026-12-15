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
