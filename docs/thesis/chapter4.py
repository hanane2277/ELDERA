# Chapter 4 of the FYP2 thesis (called from build_thesis.py).
# Prose: the student's humanized texts (CH4). Tables and diagrams: from SRS Version 2.0 / SDD Version 2.0 (docs/srs).
import copy, os, re, sys
from lxml import etree
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'srs'))
from srs_usecases import USE_CASES as UC  # noqa: E402
from ch4_changes import NEW_UC_DESC, DESC_FIX, REWRITTEN, EXTRA_LINES, SD_REDRAWN, AD_REDRAWN  # noqa: E402

PNG = os.path.join(HERE, '..', 'srs', 'diagrams', 'png')
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
q = lambda t: f'{{{W}}}{t}'
TEXT_W, MAX_H = 5200000, 8000000          # EMU: text width of the thesis page, highest picture with room for the caption

# Humanized texts from the student (None = not received yet; build with --draft to use the drafts below).
CH4 = {k: None for k in ('1', '2', '3A', '3B', '3C', '3D', '3E', '5', '7', '8', '9', '10', '11', '13', '18', '19', '20', '23')}

# Humanized by the student on 27 Nov 2026; only the NEW parts are used (FYP1 sentences stay). Meaning fixes are marked "fix".
CH4.update({
    '1': 'During PSM 1, initial versions were developed for the application requirements and design. Following this, these were further '
         'developed throughout the 4 Sprints of PSM 2. This development is documented in Version 2.0 of both the Software Requirements '
         'Specification (SRS) and the Software Design Description (SDD).',                       # fix: "relates to" -> "is documented in"
    '3A': 'Eligible care workers are those that are free and within a 10km radius of the elderly user. They are ranked according to '
          'distance from the elderly user, as well as their rating and level of experience.',  # fix: "the person" -> "the elderly user"
    '3B': 'If the selected care worker refuses a request, or does not reply within 30 minutes, the request is then automatically presented '
          'to the next care worker in line. Care workers can log both the beginning and end of a care session. Elderly users and/or family '
          'members can then rate the care worker.',                                              # fix: "People" -> "Elderly users"
    '3C': 'This is achieved by pressing and holding the SOS button for 3 seconds.',               # fix: press-and-hold
    '3D': 'Where there is no internet access, the app will still text (SMS) the emergency contact containing information regarding the location.',
    '3E': 'Elderly users, family members and/or care workers can edit a person’s medication list and the times at which they should '
          'take it. Even without internet access, a phone will still sound a reminder.',        # fix: "People" -> "Elderly users"
    '5': 'Additional functionality was introduced in PSM 2. Approval must be gained from an elderly person prior to a family member '
         'viewing their information. An elderly user is able to enter how they are feeling on a daily basis (Good, Okay or Not well). The '
         'family are informed if an elderly person has entered ‘Not well’. Users (either elderly, family or carer) can also log an '
         'elderly person’s blood pressure and blood glucose levels. Family members are alerted when these values are not within the '
         'correct range. Using this information, a rule based wellbeing score is generated between 0 and 100 and for each item contributing '
         'to the score a simple explanation is given. The family are informed if the wellbeing score is classed as Medium or High. If an '
         'elderly person has neither opened the app nor responded to the mood query by 12:00 then a ‘no news’ alert is issued.',
         # fix: "health score" -> "wellbeing score"; "not accessed or responded" -> "neither opened the app nor responded"
    '7': 'In PSM 2, pictograms were also displayed for each function. The main screens can be read aloud by the application and the text '
         'has been made so that it complies with the WCAG 2.1 AA contrast ratio.',                # fix: not "screen readers"
    '11': 'Throughout PSM 2 the design was adjusted so that it corresponded to the implemented system. Further, eight additional use cases '
          '(UC021-UC028) were developed. Eleven sequence diagrams and ten activity diagrams were also re-drawn. In addition to this, the '
          'architecture, database and navigation diagrams were amended in accordance with SRS Version 2.0 and SDD Version 2.0.',
    '13': 'In addition to the use cases above, 8 additional use cases have been defined for PSM 2. Caregivers can update the progress of a '
          'service (UC021). Older people and families can provide feedback on a caregiver having had a service provided (UC022). '
          'Medication can also be handled (UC023). Older people can accept family connections (UC024) and can also log their mood (UC025). '
          'Family can access information regarding an older person’s well-being (UC026). Health data can be entered (UC027). Users can '
          'also reset their lost password (UC028).',
          # fix: not only "administrator" use cases; "update a service" -> "update the progress of a service"; "change" -> "reset"
    '18': '(PSM 2) Improvements have been made to the architecture. The Android app uses the MVVM design and has a repository for each '
          'feature. The server is also separated into routes, services and repositories. Within this, the rule driven model for the '
          'wellbeing functionality and planned processes (such as the missed medication and ‘no news’ alerts) are implemented. Chat '
          'and notification information can be sent and received in real time between the server and app via the Socket.IO service. Reset '
          'codes for passwords are emailed through to users by the Brevo email service. Both the server and database have been hosted on '
          'the Railway cloud platform.',                                                          # fix: "out-of-date" -> "missed" medication
    '19': 'During PSM 2 the database grew from seven entities to 16 tables. The medicine alert has been further broken down into three '
          'tables; medicine, daily reminder times and dose log. Family relationships are now in their own table which documents the older '
          'person’s consent. Additional tables have also been included for carer ratings, device notification tokens, password change '
          'codes, responses to a mood questionnaire, health data and well being alerts. The original User table containing details of user '
          'type has also been retained. Below is the amended entity relationship diagram.',
          # fix: not "introduced 16 tables"; "appointment times and dosing"; "assessment scores"; "access keys"
    '23': 'These are the prototype screens. Following PSM 1, during PSM 2 the interface was again improved so that it is easier to use. It '
          'uses a green and white colour theme. Line icons are shown and there is an image representing each option. Furthermore, there '
          'are buttons which allow text to be spoken out loud. Finally there is also an SOS button that is held for 3 seconds. Screens of '
          'the actual implemented application can be seen in Chapter 5.',                       # fix: "a 3 second SOS button"
})

DRAFT = {
    '1': 'The requirements and the design were first produced during PSM 1 and were then updated during the four PSM 2 Sprints. The '
         'updated parts follow Version 2.0 of the Software Requirements Specification (SRS) and of the Software Design Description (SDD).',
    '2': 'Users who forget their password can reset it with a six-digit code that is sent to their email address.',
    '3A': 'Only caregivers who are available and within 10 km of the elderly user are considered, and they are ranked by proximity, '
          'ratings, and experience.',
    '3B': 'If the chosen caregiver declines the request or does not answer within 30 minutes, the request is offered automatically to '
          'the next caregiver in the list. The caregiver marks the start and the end of the service, and the elderly user or a family '
          'member can then rate the caregiver.',
    '3C': 'This is done by holding the SOS button for three seconds.',
    '3D': 'If there is no internet connection, the application sends a text message (SMS) with the location to the emergency contact instead.',
    '3E': 'The elderly user, a linked family member or the assigned caregiver can add and change the medicines and their daily reminder '
          'times, and the reminders ring on the phone even without internet.',
    '5': 'During PSM 2, further functional requirements were added. A family member\'s link request must be approved by the elderly user '
         'before any information is shared. The elderly user can answer a daily mood question (Good, Okay or Not well), and the family is '
         'told when the answer is Not well. The elderly user, a family member or the caregiver can record blood pressure and blood sugar '
         'readings, and the family is notified when a reading is out of range. From these data, the system calculates a rule-based '
         'wellbeing score from 0 to 100 with a plain reason for each factor. It alerts the family when the level is Medium or High, and '
         'sends a "no news" alert when the elderly user has neither opened the application nor answered the mood question by 12:00.',
    '7': 'In PSM 2, every action used by the elderly user was also shown with a picture, the main screens can be read aloud, and the '
         'text colours meet the WCAG 2.1 AA contrast ratio.',
    '8': 'In addition, an SOS alert must reach the connected helpers within five seconds, and medication reminders must ring at the '
         'scheduled minute.',
    '9': 'In the implemented system, passwords are hashed with bcrypt, repeated login attempts from one network are limited, and a family '
         'member can see an elderly user\'s information only after the elderly user has approved the link.',
    '10': 'The system requires an active internet connection for most functions; only the medication reminders and the emergency text '
          'message (SMS) also work offline. The application was tested on Android versions up to Android 17.',
    '11': 'During PSM 2 the design was updated to match the implemented system: eight use cases (UC021 to UC028) were added, eleven '
          'sequence diagrams and ten activity diagrams were redrawn, and the architecture, database and navigation diagrams were updated, '
          'following SRS Version 2.0 and SDD Version 2.0.',
    '13': 'In PSM 2, eight use cases were added: caregivers can update the progress of a service (UC021), elderly users and family members '
          'can rate a caregiver after a completed service (UC022), medicines can be managed in the application (UC023), elderly users '
          'respond to family link requests (UC024) and record their daily mood (UC025), family members can view the wellbeing insight '
          '(UC026), health readings can be recorded (UC027), and users can reset a forgotten password (UC028).',
    '18': 'In PSM 2 the architecture was refined. The Android application follows the MVVM pattern with a repository for each feature, and '
          'the server is organised into routes, services and repositories. The server also runs the rule-based wellbeing model and '
          'scheduled jobs, such as the checks for missed medicines and for the "no news" alert. Socket.IO delivers chat messages and '
          'notifications instantly while the application is open, the Brevo email service sends the password reset codes, and the server '
          'and the database were deployed on the Railway cloud platform.',
    '19': 'During PSM 2 the database grew from seven entities to sixteen tables. The medication reminder was divided into three tables '
          '(medicine, daily times and dose log), family links became a separate table that records the elderly user\'s approval, and new '
          'tables were added for caregiver ratings, device tokens, password reset codes, mood answers, health readings and wellbeing '
          'alerts. The single User table with a user type was kept. The updated entity relationship diagram is shown below.',
    # {dd} = "4.29 through 4.35" style range is not needed here; {t} = number of the new table of all database tables
    '20': 'These seven tables show the database design of PSM 1. Table {t} lists the sixteen tables of the implemented database, and the '
          'complete data dictionary of every table is given in Section 4.2 of SDD Version 2.0.',
    '23': 'These screens are the prototypes produced in PSM 1. During PSM 2 the interface was redesigned to be clearer for elderly users, '
          'with a green and white colour scheme, line icons, pictures for every choice, read-aloud buttons and an SOS button that is held '
          'for three seconds. The screens of the implemented application are presented in Chapter 5.',
}

# Table 4.36 (from SDD Version 2.0, Table 4.1)
DB_TABLES = [
    ('caregiver_rating', 'One 1 to 5 star rating per completed request'),
    ('caregiver_recommendation', 'Top-5 caregivers of a request with score, rank and offer status'),
    ('chat_message', 'Chat messages between two users'), ('device_token', 'FCM tokens of the user\'s phones'),
    ('family_link', 'Link between a family member and an elderly user, approved by the elderly user'),
    ('health_reading', 'Blood pressure and blood sugar readings with their status'),
    ('medication', 'Medicines of an elderly user'), ('medication_log', 'Taken or missed result of each dose'),
    ('medication_schedule', 'Daily reminder times of a medicine'), ('mood_checkin', 'The elderly user\'s mood answer for each day'),
    ('notification', 'Every notification sent to a user'), ('password_reset', 'Single-use password reset codes (only the hash is stored)'),
    ('service_request', 'Service and companionship requests with their status'), ('sos_alert', 'Emergency alerts with location and status'),
    ('users', 'All accounts of the four roles; role fields are used only by that role'),
    ('wellbeing_alert', 'Wellbeing and no news alerts already sent (once a day)'),
]


# ============================================================================ helpers
def _strip_ids(e):
    for x in e.iter():
        for a in list(x.attrib):
            if a.endswith('}paraId') or a.endswith('}textId'):
                del x.attrib[a]
    for b in e.iter(q('lastRenderedPageBreak')):
        b.getparent().remove(b)
    for tag in ('bookmarkStart', 'bookmarkEnd'):
        for b in list(e.iter(q(tag))):
            b.getparent().remove(b)
    return e


def clone(T, e):
    return _strip_ids(copy.deepcopy(e))


def add_media(T, path):
    if not hasattr(T, 'media'):
        T.media = {}
        T.rels = etree.fromstring(T.z.read('word/_rels/document.xml.rels'))
        T.next_rid = 1 + max(int(r.get('Id')[3:]) for r in T.rels if r.get('Id', '').startswith('rId') and r.get('Id')[3:].isdigit())
        T.next_docpr = 900000
    name = f'media/fyp2_{os.path.splitext(os.path.basename(path))[0]}.PNG'   # the package declares the PNG extension
    rid = None
    for r in T.rels:
        if r.get('Target') == name:
            rid = r.get('Id')
    if rid is None:
        rid = f'rId{T.next_rid}'; T.next_rid += 1
        etree.SubElement(T.rels, '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship',
                         Id=rid, Type=f'{R}/image', Target=name)
        T.media['word/' + name] = open(path, 'rb').read()
    return rid


def set_picture(T, e, png):
    """Replace the (only) picture in paragraph e by png; width = text width, height from the picture's aspect ratio."""
    path = os.path.join(PNG, png + '.png')
    w, h = Image.open(path).size
    cx = TEXT_W; cy = int(cx * h / w)
    if cy > MAX_H:
        cy = MAX_H; cx = int(cy * w / h)
    blips = list(e.iter(f'{{{A}}}blip'))
    assert len(blips) == 1, (png, len(blips))
    blips[0].set(f'{{{R}}}embed', add_media(T, path))
    for ext in list(e.iter(f'{{{WP}}}extent')) + list(e.iter(f'{{{A}}}ext')):
        if ext.get('cx') is not None:
            ext.set('cx', str(cx)); ext.set('cy', str(cy))
    for d in e.iter(f'{{{WP}}}docPr'):
        T.next_docpr += 1; d.set('id', str(T.next_docpr))
    return e


def caption_tail(e, text):
    """Set the words after the field numbers of a caption ("Figure 4.2 <text>")."""
    kids = list(e)
    last = max(i for i, k in enumerate(kids) if k.tag == q('fldSimple') or
               (k.tag == q('r') and k.find(q('fldChar')) is not None and k.find(q('fldChar')).get(q('fldCharType')) == 'end'))
    tail = [k for k in kids[last + 1:] if k.tag == q('r') and k.find(q('t')) is not None]
    tail[-1].find(q('t')).text = ' ' + text
    tail[-1].find(q('t')).set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    for r in tail[:-1]:
        e.remove(r)
    return e


def set_seq(e, number):
    """Set the shown number of the SEQ field of a caption (Word recalculates it anyway)."""
    in_seq = False
    for x in e.iter():
        if x.tag == q('fldSimple') and 'SEQ' in x.get(q('instr'), ''):
            next(x.iter(q('t'))).text = str(number); return
        if x.tag == q('instrText') and 'SEQ' in (x.text or ''):
            in_seq = True
        elif in_seq and x.tag == q('t'):
            x.text = str(number); return


def cell_lines(T, tc, lines):
    ps = tc.findall(q('p'))
    proto = ps[0]
    for p in ps[1:]:
        tc.remove(p)
    for i, line in enumerate(lines):
        p = proto if i == 0 else clone(T, proto)
        if i:
            tc.append(p)
        T.set_text(p, line)


def cell_add(T, tc, lines):
    ps = [p for p in tc.findall(q('p')) if T.text(p).strip()]
    if len(ps) == 1 and T.text(ps[0]).strip().lower().startswith('none'):
        cell_lines(T, tc, lines); return
    for line in lines:
        p = clone(T, ps[-1]); T.set_text(p, line); ps[-1].addnext(p); ps.append(p)


def uc_rows(tbl):
    rows = {}
    for tr in tbl.findall(q('tr')):
        tcs = tr.findall(q('tc'))
        label = ''.join(t.text or '' for t in tcs[0].iter(q('t'))).strip()
        rows[label.split('(')[0].split('-')[0].strip().lower()] = tcs[1]
    return rows   # keys: use case id, use case name, description, actor, pre, normal flow, alternative flow, exception flow, post


def fill_uc(T, tbl, u, desc=None, full=True):
    uc = UC[u]; rows = uc_rows(tbl)
    if full:
        cell_lines(T, rows['use case id'], [u])
        cell_lines(T, rows['use case name'], [uc['name']])
        if desc:
            cell_lines(T, rows['description'], [desc])
        cell_lines(T, rows['actor'], [uc['actors']])
        cell_lines(T, rows['pre'], [uc['pre']])
        cell_lines(T, rows['normal flow'], [f'{i}. {s}' for i, s in enumerate(uc['nf'], 1)])
        cell_lines(T, rows['alternative flow'], [f'AF{i}. {s}' for i, s in enumerate(uc['af'], 1)] or ['None.'])
        cell_lines(T, rows['exception flow'], [f'EF{i}. {s}' for i, s in enumerate(uc['ef'], 1)] or ['None.'])
        cell_lines(T, rows['post'], [uc['post']])


def add_lines(T, tbl, u):
    """UC010 etc.: the PSM 1 lines stay; the new AF/EF lines of Version 2.0 are added at the end."""
    from srs_usecases import from_psm1
    old = from_psm1(u, UC[u]['actors'])
    rows = uc_rows(tbl)
    for key, k, pre in (('af', 'alternative flow', 'AF'), ('ef', 'exception flow', 'EF')):
        new = UC[u][key][len(old[key]):]
        if new:
            n0 = len(old[key])
            cell_add(T, rows[k], [f'{pre}{n0 + i}. {s}' for i, s in enumerate(new, 1)])


# ============================================================================ chapter 4
def chapter4(T, draft=False):
    for n, s in ((552, 'This chapter will describe'), (556, 'The functional capabilities'), (557, 'Elderly users shall have'),
                 (558, 'Failure of an elderly'), (560, 'Non-functional requirements are'), (561, 'With respect to usability'),
                 (562, 'With regard to performance'), (563, 'As regards security'), (565, 'Finally, with respect to compatibility'),
                 (567, 'This section presents the design'), (573, 'Twenty use cases'), (671, 'Table 4.20 presents'), (674, 'Table'),
                 (682, 'Figure 4.2 illustrates'), (684, 'Figure'), (751, 'Figure 4.20 illustrates'), (754, 'Figure'),
                 (837, 'Figure 4.40 presents'), (839, 'Figure'), (845, 'Figure 4.41 presents'), (846, 'The Smart Elder Care Mobile'),
                 (852, 'The ERD is essentially'), (859, 'The data dictionary provides'), (888, 'Table 4.27 presents'), (890, 'Table'),
                 (894, 'The interface design'), (967, 'Figure 4.57'), (980, 'This chapter presented')):
        T.check(n, s)
    for k in ('2', '8', '9', '10', '20'):          # the student kept these as written (27 Nov 2026)
        CH4[k] = CH4[k] or DRAFT[k]
    missing = [k for k, v in CH4.items() if not v]
    if missing and not draft:
        raise SystemExit(f'Chapter 4: humanized texts missing {missing} (use --draft for a test build)')
    X = {k: (v or DRAFT[k]) for k, v in CH4.items()}
    first, last = T.p(551), T.p(980)          # chapter 4 range, for the renumbering at the end

    def append(n, text):
        e = T.p(n); runs = e.findall(q('r'))
        sep = '' if (T.text(e).endswith(' ')) else ' '
        e.append(T._run(sep + text, runs[-1]))

    # 1-4: introduction and functional requirements
    T.replace(552, 'This chapter will describe', 'This chapter describes'); append(552, X['1'])
    T.replace(556, 'the proposed system will meet', 'the proposed system meets')
    T.replace(556, 'using their username and password', 'using their email address, phone number or username and their password')
    T.replace(556, 'will be developed to limit', 'was developed to limit'); append(556, X['2'])
    T.set_text(T.p(557),
               'Elderly users shall have the capability to enter service requests and companion requests. When a request is entered, the '
               'system produces a list of eligible caregivers via a rule-based artificial intelligence (AI) algorithm. ' + X['3A'] +
               ' Elderly users then have the option to choose one of the suggested caregivers. ' + X['3B'] + ' At any point in time, '
               'elderly users may activate an emergency SOS alert. ' + X['3C'] + ' Upon activation of the SOS alert, the system '
               'immediately issues emergency alerts to the designated caregivers and linked family members, while recording the date and '
               'time and geographic location of the alert. ' + X['3D'] + ' Medication reminders are provided by the system, which '
               'automatically sends reminders based upon an elderly user\'s pre-defined medication regimen. ' + X['3E'] + ' Should an '
               'elderly user fail to acknowledge a reminder, the system re-sends the reminder after 15 minutes.')
    for a, b in ((' Failure of an elderly user to acknowledge the second reminder will result in', 'Failure of an elderly user to acknowledge the second reminder results in'),
                 ('Family members will be able to observe', 'Family members are able to observe'),
                 ('capability will exist', 'capability exists'), ('the system will contain', 'the system contains'),
                 ('An administrator panel will be provided', 'An administrator panel is provided')):
        if a in T.text(T.p(558)):
            T.replace(558, a, b)
        else:
            assert a.strip() and b in T.text(T.p(558)) or a.strip() in T.text(T.p(558)), a
            T.replace(558, a.strip(), b)
    # 5: new paragraph; the new one becomes the last paragraph of the section (Para4lines), 558 gets the normal spacing
    p5 = T.clone(558, X['5'])
    T.p(558).replace(T.p(558).find(q('pPr')), copy.deepcopy(T.p(557).find(q('pPr'))))
    T.p(558).addnext(p5)
    # 6-10: non-functional requirements
    T.replace(560, 'that will be required to be achieved', 'that are required to be achieved')
    T.replace(561, 'All text; icons and buttons', 'All text, icons and buttons'); append(561, X['7'])
    append(562, X['8']); append(563, X['9'])
    T.replace(565, 'The system will require an active internet connection to operate and will not allow for offline functionality.', X['10'])
    # 11-13: project design and use case diagram
    T.replace(567, 'and will be used as the base', 'and were used as the base'); append(567, X['11'])
    set_picture(T, T.p(570), 'use_case_diagram')
    T.replace(573, 'Twenty use cases', 'Twenty-eight use cases')
    T.replace(573, 'All twenty identified', 'All twenty-eight identified')
    T.replace(573, 'and tracking requests.', 'and tracking requests. ' + X['13'])

    # 14: Tables 4.1 to 4.20 updated from SRS Version 2.0
    uc_tbl = {}
    for i in range(1, 21):
        u = f'UC{i:03d}'
        tbl = next(e for e in T.el[574:675] if e.tag == q('tbl') and T.text(e.findall(q('tr'))[0]).replace('Use Case ID', '').strip() == u)
        uc_tbl[u] = tbl
    # supervisor's review (12 Dec 2026): every table is filled from SRS Version 2.0, so actors, names and flows are the same
    # as in the SRS and every step of a flow is on its own line
    for u in uc_tbl:
        fill_uc(T, uc_tbl[u], u)
    for u, (a, b) in DESC_FIX.items():
        d = uc_rows(uc_tbl[u])['description']
        txt = ''.join(t.text or '' for t in d.iter(q('t')))
        assert a in txt, (u, a)
        cell_lines(T, d, [txt.replace(a, b).strip()])
    for u, tbl in uc_tbl.items():                     # caption and the sentence before the table use the SRS name
        cap = tbl.getnext()
        while cap is not None and not (cap.tag == q('p') and T.text(cap).replace('\u200e', '').strip().startswith('Table')):
            cap = cap.getnext()
        caption_tail(cap, f'Use Case Description \u2014 {u}: {UC[u]["name"]}')
        intro = tbl.getprevious()
        while intro is not None and not T.text(intro).strip():
            intro = intro.getprevious()
        if f'({u})' in T.text(intro):
            T.set_text(intro, re.sub(r'for the .+? use case \(' + u + r'\)', f'for the {UC[u]["name"]} use case ({u})', T.text(intro)))

    # 15: new Tables 4.21 to 4.28 after Table 4.20
    anchor = T.p(675)
    for u in sorted(NEW_UC_DESC):
        intro = T.clone(671, f'Table 4.xx presents the use case description for the {UC[u]["name"]} use case ({u}).')
        tbl = clone(T, T.p(672)); fill_uc(T, tbl, u, desc=NEW_UC_DESC[u])
        cap = caption_tail(clone(T, T.p(674)), f'Use Case Description — {u}: {UC[u]["name"]}')
        blank = clone(T, T.p(675))
        for e in (intro, tbl, cap, blank):
            anchor.addnext(e); anchor = e

    # 16: sequence diagrams
    sd_pic = {'UC001': 683, 'UC003': 687, 'UC004': 690, 'UC005': 693, 'UC006': 696, 'UC007': 699, 'UC008': 702, 'UC009': 705,
              'UC013': 721, 'UC018': 744}
    for u, n in sd_pic.items():
        set_picture(T, T.p(n), u.lower() + '_sd')
    assert set(sd_pic) | {'UC002'} == set(SD_REDRAWN)
    T.replace(682, 'for the Register / Login use case', 'for the Register use case')
    caption_tail(T.p(684), 'Sequence Diagram SD001 — Register / Login (Register)')
    login = [T.clone(686, 'Figure 4.xx illustrates the sequence diagram for the Login use case, showing the interaction between the '
                          'actor and the system objects over time.'),
             set_picture(T, clone(T, T.p(687)), 'uc002_sd'),
             caption_tail(clone(T, T.p(688)), 'Sequence Diagram SD001 — Register / Login (Login)')]
    anchor = T.p(684)
    for e in login:
        anchor.addnext(e); anchor = e
    anchor = T.p(754)
    for i, u in enumerate(sorted(NEW_UC_DESC), 20):
        for e in (T.clone(751, f'Figure 4.xx illustrates the sequence diagram for the {UC[u]["name"]} use case, showing the interaction '
                               'between the actor and the system objects over time.'),
                  set_picture(T, clone(T, T.p(752)), u.lower() + '_sd'),
                  caption_tail(clone(T, T.p(754)), f'Sequence Diagram SD{i:03d} — {UC[u]["name"]}')):
            anchor.addnext(e); anchor = e
    sd_last_caption = anchor

    # 17: activity diagrams
    ad_pic = {'UC001': 769, 'UC002': 773, 'UC003': 777, 'UC004': 780, 'UC005': 783, 'UC006': 786, 'UC007': 789, 'UC008': 792,
              'UC009': 795, 'UC018': 830}
    assert set(ad_pic) == set(AD_REDRAWN)
    for u, n in ad_pic.items():
        set_picture(T, T.p(n), u.lower() + '_ad')
    anchor = T.p(839)
    for u in sorted(NEW_UC_DESC):
        for e in (T.clone(837, f'Figure 4.xx presents the activity diagram for the {UC[u]["name"]} use case, showing the flow of '
                               'activities performed by the user and the system.'),
                  set_picture(T, clone(T, T.p(838)), u.lower() + '_ad'),
                  caption_tail(clone(T, T.p(839)), f'Activity Diagram AD{int(u[2:]):03d} — {UC[u]["name"]}')):
            anchor.addnext(e); anchor = e

    # 18: architecture
    T.replace(846, 'using Kotlin in Android Studio', 'using Kotlin and Jetpack Compose in Android Studio')
    T.replace(846, 'it will manage', 'it manages'); append(846, X['18'])
    # The FYP1 picture floated inside this paragraph; with the longer text it would cover the words, so the new picture
    # stands in its own paragraph between the text and the caption, like the other figures.
    for r in T.p(846).findall(q('r')):
        if r.find(q('drawing')) is not None:
            T.p(846).remove(r)
    T.p(848).addprevious(set_picture(T, clone(T, T.p(687)), 'sdd_architecture'))
    # 19: ERD
    T.p(852).addnext(T.clone(852, X['19']))
    set_picture(T, T.p(854), 'sdd_erd')
    # 21: data dictionary sentences (capital letters)
    for n, a, b in ((860, 'the user Table', 'the User Table'), (864, 'the service Request Table', 'the Service Request Table'),
                    (870, 'the sOS Alert Table', 'the SOS Alert Table'), (874, 'the medication Reminder Table', 'the Medication Reminder Table'),
                    (878, 'the notification Table', 'the Notification Table'), (884, 'the chat Message Table', 'the Chat Message Table'),
                    (888, 'the caregiver Recommendation Table', 'the Caregiver Recommendation Table')):
        T.replace(n, a, b)
    # 22: new table of all database tables after Table 4.27
    intro = T.clone(888, 'Table 4.xx lists the tables of the implemented database.')
    tbl = clone(T, T.p(889))
    grid = tbl.find(q('tblGrid')).findall(q('gridCol'))
    grid[0].set(q('w'), '3000'); grid[1].set(q('w'), '6017')
    for g in grid[2:]:
        g.getparent().remove(g)
    rows = tbl.findall(q('tr'))
    for tr in rows:
        for tc in tr.findall(q('tc'))[2:]:
            tr.remove(tc)
    for tr in rows[2:]:
        tbl.remove(tr)
    cell_lines(T, rows[0].findall(q('tc'))[0], ['Table']); cell_lines(T, rows[0].findall(q('tc'))[1], ['Description'])
    for r in rows[0].iter(q('r')):                     # header words bold, as in the other data dictionary tables
        rpr = r.find(q('rPr'))
        if rpr is None:
            rpr = etree.SubElement(r, q('rPr')); r.insert(0, rpr)
        pos = sum(1 for c in rpr if c.tag in (q('rStyle'), q('rFonts')))   # w:b comes right after rStyle/rFonts
        rpr.insert(pos, etree.Element(q('bCs'))); rpr.insert(pos, etree.Element(q('b')))
    proto = rows[1]
    for k, (name, desc) in enumerate(DB_TABLES):
        tr = proto if k == 0 else copy.deepcopy(proto)
        if k:
            tbl.append(tr)
        cell_lines(T, tr.findall(q('tc'))[0], [name]); cell_lines(T, tr.findall(q('tc'))[1], [desc])
    cap = caption_tail(clone(T, T.p(890)), 'Tables of the Implemented Database')
    anchor = T.p(890)
    for e in (clone(T, T.p(891)), intro, tbl, cap):
        anchor.addnext(e); anchor = e
    db_caption = cap
    # 23: interface design
    T.replace(894, 'will be laid out', 'were laid out'); append(894, X['23'])
    # 24: navigation
    T.replace(967, 'chat screen, and profile management screen.',
              'chat screen, profile management screen, and the My Health and My Family screens and the mood check-in card added in PSM 2.')
    T.replace(968, 'availability setting screen, and chat screen.',
              'availability setting screen, chat screen, and the New Requests and My Schedule screens added in PSM 2.')
    T.replace(969, 'notification screen, and chat screen.',
              'notification screen, chat screen, and the wellbeing, health readings and link relative screens added in PSM 2.')
    for n, role in ((971, 'elderly'), (973, 'caregiver'), (975, 'family'), (977, 'admin')):
        set_picture(T, T.p(n), f'sdd_nav_{role}')
    # 25: summary
    T.replace(980, 'the use case diagram with twenty use cases, ten sequence diagrams, eleven activity diagrams, and the system architecture design',
              'the use case diagram with twenty-eight use cases, their use case descriptions, sequence diagrams and activity diagrams, and '
              'the system architecture design')
    T.replace(980, 'data dictionary covering seven entities.',
              'data dictionary covering seven entities, which grew to sixteen tables in the implemented database.')
    T.replace(980, 'The following chapter presents the conclusion of this project.',
              'The following chapter presents the implementation and testing of the application.')

    # Use case names in the diagram captions and sentences as in the use case diagram and SRS (supervisor's review)
    names = [(r'Trigger SOS Alert', 'Trigger SOS'), (r'Approve Caregiver(?!s)', 'Approve Caregivers'), (r'Set availability', 'Set Availability'),
             (r'Monitor Request(?!s)', 'Monitor Requests')]
    seg_all = list(T.body)
    for e in seg_all[seg_all.index(first):seg_all.index(last)]:
        if e.tag != q('p'):
            continue
        for t in e.iter(q('t')):
            if t.text:
                for a, b in names:
                    t.text = re.sub(a, b, t.text)
    # Table: the sequence diagram numbers of this chapter and of SDD Version 2.0 (they are numbered differently)
    from sdd_model import MODULES as SDD_MODULES
    sdd, k = {}, 0
    for code, m in SDD_MODULES.items():
        for u in m['ucs']:
            k += 1; sdd[u] = f'SD{k:03d}'
    thesis_sd = {'UC001': 'SD001', 'UC002': 'SD001'}
    for i in range(3, 21):
        thesis_sd[f'UC{i:03d}'] = f'SD{i - 1:03d}'
    for i, u in enumerate(sorted(NEW_UC_DESC), 20):
        thesis_sd[u] = f'SD{i:03d}'
    from chapter5 import table as make_table
    xref = make_table(T, T.p(889), [['Use case', 'Name', 'Sequence diagram in this chapter', 'Sequence diagram in SDD Version 2.0']] +
                      [[u, UC[u]['name'], thesis_sd[u], sdd[u]] for u in sorted(UC)])
    xcap = caption_tail(clone(T, T.p(890)), 'Sequence Diagram Identifiers in this Chapter and in SDD Version 2.0')
    xintro = T.clone(751, 'The sequence diagrams of this chapter keep the numbers of Version 1.0, while SDD Version 2.0 numbers them '
                          'module by module. Table 4.xx gives both numbers for every use case.')
    anchor = sd_last_caption
    for e in (xintro, xref, xcap):
        anchor.addnext(e); anchor = e

    # Renumbering: every "Figure 4.N" / "Table 4.N" sentence names the next caption of its kind.
    body = list(T.body)
    seg = body[body.index(first):body.index(last)]
    caps = {'Figure': [], 'Table': []}
    refs = {'Figure': [], 'Table': []}
    dd = T.p(859)
    for e in seg:
        if e.tag != q('p') or e is dd:
            continue
        sty = e.find(q('pPr') + '/' + q('pStyle'))
        txt = T.text(e).replace('‎', '').strip()
        if sty is not None and sty.get(q('val')) == 'Caption' and re.match(r'(Figure|Table) 4\.\d+', txt):
            kind = txt.split()[0]
            caps[kind].append(e); set_seq(e, len(caps[kind]))
        elif re.search(r'(Figure|Table) 4\.(\d+|xx)', txt):
            refs[re.search(r'(Figure|Table) 4\.', txt).group(1)].append(e)
    for kind in caps:
        assert len(caps[kind]) == len(refs[kind]), (kind, len(caps[kind]), len(refs[kind]))
        for k, e in enumerate(refs[kind], 1):
            for t in e.iter(q('t')):
                if t.text and re.search(rf'{kind} 4\.(\d+|xx)', t.text):
                    t.text = re.sub(rf'{kind} 4\.(\d+|xx)', f'{kind} 4.{k}', t.text, count=1)
                    break
            else:
                raise AssertionError(T.text(e))
    tnum = lambda e: caps['Table'].index(e) + 1
    dd_first, dd_last = tnum(next(c for c in caps['Table'] if 'User Table' in T.text(c))), tnum(next(c for c in caps['Table'] if 'Caregiver Recommendation Table' in T.text(c)))
    T.replace(859, 'Tables 4.11 through 4.17', f'Tables 4.{dd_first} through 4.{dd_last}')
    append(859, X['20'].replace('{t}', f'4.{tnum(db_caption)}'))
    print(f'Chapter 4: {len(caps["Table"])} tables, {len(caps["Figure"])} figures, new media {len(T.media)}')
