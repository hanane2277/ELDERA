# Use case diagram, context diagram, domain model and state machine diagrams of SRS Version 2.0.
#   python structural.py
import html, os
from drawio_gen import Diagram, export_png, FONT

HERE = os.path.dirname(os.path.abspath(__file__))
ARROW = 'html=1;endArrow=classic;endFill=1;strokeColor=#000000;' + FONT
DASH = 'html=1;endArrow=open;endFill=0;dashed=1;strokeColor=#000000;' + FONT
LINE = 'html=1;endArrow=none;strokeColor=#000000;' + FONT
ACTOR = 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;' + FONT


def out(dg, name):
    src = os.path.join(HERE, 'drawio', f'{name}.drawio')
    dg.save(src)
    export_png(src, os.path.join(HERE, 'png', f'{name}.png'))


# ------------------------------------------------------------------ use case diagram
def use_case_diagram():
    dg = Diagram()
    names = {'001': 'Register', '002': 'Login', '003': 'Trigger SOS', '004': 'Receive Medication\nReminder',
             '005': 'Request Service', '006': 'Request\nCompanionship', '007': 'Recommend Caregiver',
             '008': 'View Elderly Updates', '009': 'Respond to Requests', '010': 'Manage Users', '011': 'Send Message',
             '012': 'View Request Status', '013': 'Cancel Request', '014': 'Manage Profile', '015': 'Set Availability',
             '016': 'View Assigned\nRequests', '017': 'Receive Notifications', '018': 'Link to Elderly User',
             '019': 'Approve Caregivers', '020': 'Monitor Requests', '021': 'Update Service\nProgress',
             '022': 'Rate Caregiver', '023': 'Manage Medication', '024': 'Respond to Link\nRequest',
             '025': 'Record Daily Mood', '026': 'View Wellbeing\nInsight', '027': 'Record Health\nReading',
             '028': 'Reset Password'}
    # Shared use cases sit in a middle band; each actor's own use cases sit above or below that band,
    # so every line reaches its use case without crossing another ellipse.
    W, H, GAP = 180, 52, 68
    band = 620
    place = {}
    for i, u in enumerate(['025', '003', '004', '005', '006', '012', '013', '024']):
        place[u] = (330, 60 + i * GAP)
    place['007'] = (600, 60 + 3.5 * GAP)
    for i, u in enumerate(['001', '002', '028', '014', '017', '011', '023', '027', '022']):   # shared column (022 moved here: fewer crossings)
        place[u] = (600, band + i * GAP)
    for i, u in enumerate(['018', '008', '026']):
        place[u] = (330, band + 8 * GAP + 110 + i * GAP)
    for i, u in enumerate(['015', '016', '009', '021']):
        place[u] = (870, 60 + 4 * GAP + i * GAP)
    for i, u in enumerate(['010', '019', '020']):
        place[u] = (870, band + 8 * GAP + 110 + i * GAP)
    pos = {u: dg.vertex(x - W / 2, y, W, H, names[u].replace(chr(10), '<br>'), 'ellipse;whiteSpace=wrap;html=1;' + FONT)
           for u, (x, y) in place.items()}
    bottom = band + 12 * GAP + 130
    dg.cells.insert(0, f'<mxCell id="sys" value="Smart Elder Care Mobile Application (ELDERA)" style="rounded=0;whiteSpace=wrap;html=1;'
                       f'verticalAlign=top;fillColor=none;{FONT}fontSize=13;" vertex="1" parent="1"><mxGeometry x="200" y="10" '
                       f'width="800" height="{bottom}" as="geometry"/></mxCell>')
    actors = {'Elderly User': (60, band - 60), 'Family Member': (60, band + 8 * GAP + 60),
              'Caregiver': (1110, band - 60), 'Admin': (1110, band + 8 * GAP + 60)}
    aid = {k: dg.vertex(x, y, 34, 64, k, ACTOR) for k, (x, y) in actors.items()}
    assoc = {'Elderly User': ['001', '002', '003', '004', '005', '006', '011', '012', '013', '014', '017', '022', '023', '024', '025', '027', '028'],
             'Caregiver': ['001', '002', '009', '011', '014', '015', '016', '017', '021', '023', '027', '028'],
             'Family Member': ['001', '002', '008', '011', '014', '017', '018', '022', '023', '026', '027', '028'],
             'Admin': ['002', '010', '014', '017', '019', '020']}
    for a, ucs in assoc.items():
        for u in ucs:
            side = 'entryX=0;entryY=0.5;' if a in ('Elderly User', 'Family Member') else 'entryX=1;entryY=0.5;'
            dg.edge(aid[a], pos[u], style=LINE + side)          # UML association: no arrowhead
    dg.edge(pos['005'], pos['007'], '&lt;&lt;include&gt;&gt;', DASH)
    dg.edge(pos['006'], pos['007'], '&lt;&lt;include&gt;&gt;', DASH)
    dg.edge(pos['028'], pos['002'], '&lt;&lt;extend&gt;&gt;', DASH)
    out(dg, 'use_case_diagram')


# ------------------------------------------------------------------ context diagram
def context_diagram():
    dg = Diagram()
    box = 'rounded=0;whiteSpace=wrap;html=1;' + FONT
    ext = 'rounded=1;whiteSpace=wrap;html=1;dashed=1;' + FONT
    users = {}
    for i, a in enumerate(['Elderly User', 'Caregiver', 'Family Member', 'Administrator']):
        users[a] = dg.vertex(20, 40 + i * 110, 34, 64, a, ACTOR)
    dg.vertex(390, 10, 470, 330, 'Cloud platform (Railway)', 'rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;dashed=1;fillColor=none;' + FONT)
    app = dg.vertex(150, 160, 170, 90, '<b>ELDERA Android Application</b><br>(Kotlin, Jetpack Compose)', box)
    be = dg.vertex(420, 150, 190, 110, '<b>Backend Server</b><br>Node.js, Express<br>REST API, Socket.IO,<br>recommendation, wellbeing<br>and scheduled checks', box)
    db = dg.vertex(680, 170, 150, 70, '<b>MySQL Database</b><br>(private network)', 'shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=12;' + FONT)
    fcm = dg.vertex(420, 400, 190, 50, 'Firebase Cloud Messaging<br>(push notifications)', ext)
    mail = dg.vertex(680, 400, 150, 50, 'Email service (Brevo)', ext)
    sms = dg.vertex(150, 400, 170, 50, 'Mobile network (SMS)<br>to emergency contact', ext)
    ph = dg.vertex(150, 20, 170, 60, 'Phone services: GPS, alarms,<br>text-to-speech, speech recognition', ext)
    for a in users.values():
        dg.edge(a, app, style=LINE)
    dg.edge(app, be, 'HTTPS (REST, JSON)<br>Socket.IO', 'html=1;endArrow=classic;startArrow=classic;strokeColor=#000000;' + FONT)
    dg.edge(be, db, 'SQL', 'html=1;endArrow=classic;startArrow=classic;strokeColor=#000000;' + FONT)
    dg.edge(be, fcm, 'push request', ARROW)
    dg.edge(fcm, app, 'notification', ARROW)
    dg.edge(be, mail, 'reset code', ARROW)
    dg.edge(app, sms, 'offline SOS', ARROW)
    dg.edge(app, ph, '', 'html=1;endArrow=classic;startArrow=classic;strokeColor=#000000;' + FONT)
    out(dg, 'context_diagram')


# ------------------------------------------------------------------ domain model
CLASSES = {
    'User': (['userID', 'name', 'username', 'email', 'passwordHash', 'phoneNumber', 'role', 'address', 'latitude', 'longitude',
              'isActive', 'lastActiveAt', 'createdAt'], 560, 0),
    'Notification': (['notificationID', 'type', 'title', 'message', 'isRead', 'sentAt'], 180, 0),
    'ChatMessage': (['messageID', 'content', 'sentAt', 'isRead'], 180, 190),
    'DeviceToken': (['tokenID', 'fcmToken'], 960, 0),
    'PasswordReset': (['resetID', 'codeHash', 'expiresAt', 'attempts', 'usedAt'], 960, 120),
    'FamilyMember': ([], 0, 440),
    'FamilyLink': (['linkID', 'relationship', 'status', 'requestedAt', 'respondedAt'], 250, 420),
    'ElderlyUser': (['medicalNotes', 'emergencyContactName', 'emergencyContactPhone'], 560, 440),
    'Admin': (['adminPermissions'], 860, 440),
    'Caregiver': (['experienceYears', 'specialization', 'isAvailable', 'approvalStatus', 'ratingAvg', 'ratingCount'], 1250, 420),
    'WellbeingAlert': (['alertID', 'kind', 'alertDate', 'level', 'score', 'reasons'], 230, 720),
    'MoodCheckin': (['checkinID', 'checkinDate', 'mood'], 440, 720),
    'HealthReading': (['readingID', 'type', 'systolic', 'diastolic', 'sugar', 'sugarContext', 'status', 'measuredAt'], 640, 720),
    'SOSAlert': (['alertID', 'alertTime', 'latitude', 'longitude', 'address', 'status', 'resolvedAt', 'cancelledAt'], 840, 720),
    'ServiceRequest': (['requestID', 'requestType', 'serviceCategory', 'activity', 'description', 'scheduledAt',
                        'durationMinutes', 'address', 'latitude', 'longitude', 'status', 'createdAt', 'startedAt',
                        'completedAt', 'cancelledAt'], 1040, 980),
    'CaregiverRecommendation': (['recommendationID', 'score', 'rankPosition', 'distanceKm', 'offerStatus', 'offeredAt',
                                 'respondedAt'], 1290, 1270),
    'CaregiverRating': (['ratingID', 'stars', 'comment', 'createdAt'], 1520, 980),
    'Medication': (['medicationID', 'name', 'dosage', 'instructions', 'isActive'], 0, 720),
    'MedicationSchedule': (['scheduleID', 'timeOfDay'], 0, 1010),
    'MedicationLog': (['logID', 'scheduledFor', 'status', 'reminderCount', 'snoozeCount', 'acknowledgedAt'], 240, 1010),
}


def _mult(dg, edge_id, m, x):
    i = dg._id()
    dg.cells.append(f'<mxCell id="{i}" value="{m}" style="edgeLabel;resizable=0;html=1;{FONT}" vertex="1" connectable="0" '
                    f'parent="{edge_id}"><mxGeometry x="{x}" relative="1" as="geometry"><mxPoint as="offset"/></mxGeometry></mxCell>')


def domain_model():
    dg = Diagram()
    ids = {}
    for name, (attrs, x, y) in CLASSES.items():
        label = f'<div style="text-align:center"><b>{name}</b></div><hr size="1">' + '<br>'.join(attrs)
        h = 30 + 15 * max(1, len(attrs))
        w = 170 if len(name) < 16 else 190
        ids[name] = dg.vertex(x, y, w, h, label, 'rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=6;' + FONT)
    gen = 'html=1;endArrow=block;endFill=0;endSize=12;strokeColor=#000000;'
    for sub in ('ElderlyUser', 'Caregiver', 'FamilyMember', 'Admin'):
        dg.edge(ids[sub], ids['User'], style=gen)
    assoc = [('User', 'Notification', 'receives', '1', '0..*'), ('User', 'ChatMessage', 'sends', '1', '0..*'),
             ('User', 'DeviceToken', 'has', '1', '0..*'), ('User', 'PasswordReset', 'requests', '1', '0..*'),
             ('FamilyMember', 'FamilyLink', 'requests', '1', '0..*'), ('ElderlyUser', 'FamilyLink', 'approves', '1', '0..*'),
             ('ElderlyUser', 'WellbeingAlert', 'is subject of', '1', '0..*'), ('ElderlyUser', 'MoodCheckin', 'answers', '1', '0..*'),
             ('ElderlyUser', 'HealthReading', 'has', '1', '0..*'), ('ElderlyUser', 'SOSAlert', 'triggers', '1', '0..*'),
             ('ElderlyUser', 'ServiceRequest', 'submits', '1', '0..*', 'edgeStyle=orthogonalEdgeStyle;exitX=1;exitY=0.9;entryX=0.1;entryY=0;', ((1060, 532),)), ('Caregiver', 'ServiceRequest', 'is assigned', '0..1', '0..*', 'entryX=0.8;entryY=0;'),
             ('ServiceRequest', 'CaregiverRecommendation', 'generates', '1', '0..5'),
             ('Caregiver', 'CaregiverRecommendation', 'is ranked in', '1', '0..*'),
             ('ServiceRequest', 'CaregiverRating', 'is rated by', '1', '0..1'), ('Caregiver', 'CaregiverRating', 'receives', '1', '0..*'),
             ('ElderlyUser', 'Medication', 'takes', '1', '0..*'), ('Medication', 'MedicationSchedule', 'has', '1', '1..6'),
             ('MedicationSchedule', 'MedicationLog', 'records', '1', '0..*')]
    for a, b, label, m1, m2, *extra in assoc:
        style = LINE + 'labelBackgroundColor=#FFFFFF;' + (extra[0] if extra else '')
        e = dg.edge(ids[a], ids[b], label, style, pts=extra[1] if len(extra) > 1 else ())
        _mult(dg, e, m1, -0.8)
        _mult(dg, e, m2, 0.8)
    out(dg, 'domain_model')


# ------------------------------------------------------------------ state machine diagrams
STATE = 'swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize=26;horizontalStack=0;resizeParent=1;rounded=1;html=1;' + FONT
TR = 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=classic;endFill=1;strokeColor=#000000;labelBackgroundColor=#FFFFFF;' + FONT


def _state(dg, x, y, name, text, w=170, h=70):
    i = dg.vertex(x, y, w, h, name, 'rounded=1;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;' + FONT)
    dg.vertex(x + 1, y + 26, w - 2, 1, '', 'line;strokeWidth=1;html=1;strokeColor=#000000;')
    dg.vertex(x + 5, y + 30, w - 10, h - 34, text, 'text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;' + FONT)
    return i


def state_service_request():
    dg = Diagram()
    st = dg.vertex(285, 0, 30, 30, '', 'ellipse;html=1;shape=startState;fillColor=#000000;strokeColor=#000000;')
    p = _state(dg, 215, 90, 'Pending', 'Request saved<br>Awaiting caregiver selection')
    r = _state(dg, 215, 260, 'Recommended', 'Offered to one caregiver<br>Awaiting answer')
    a = _state(dg, 215, 440, 'Assigned', 'Caregiver accepted<br>Service scheduled')
    ip = _state(dg, 215, 600, 'InProgress', 'Service being provided')
    c = _state(dg, 215, 760, 'Completed', 'Service completed<br>Can be rated')
    x = _state(dg, 620, 440, 'Cancelled', 'Request cancelled<br>No service provided')
    end = dg.vertex(470, 900, 30, 30, '', 'ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;')
    dg.edge(st, p, 'Elderly User submits request', TR)
    dg.edge(p, r, 'Elderly User selects a<br>recommended caregiver', TR + 'exitX=0.25;exitY=1;entryX=0.25;entryY=0;')
    dg.edge(r, p, 'No recommended<br>caregiver left', TR + 'exitX=0.75;exitY=0;entryX=0.75;entryY=1;')
    dg.edge(r, r, 'Caregiver declines or no answer<br>in 30 minutes / offer to next', TR + 'exitX=0;exitY=0.25;entryX=0;entryY=0.75;',
            pts=((150, 277), (150, 313)))
    dg.edge(r, a, 'Caregiver accepts request', TR)
    dg.edge(a, ip, 'Caregiver starts service', TR)
    dg.edge(ip, c, 'Caregiver completes service', TR)
    for s in (p, r, a):
        dg.edge(s, x, 'Elderly User cancels' if s == a else '', TR + 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;' if s != a else TR + 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;',
                pts=((705, 125),) if s == p else ((705, 295),) if s == r else ())
    dg.edge(c, end, '', TR + 'exitX=0.5;exitY=1;entryX=0;entryY=0.5;', pts=((300, 915),))
    dg.edge(x, end, '', TR + 'exitX=0.5;exitY=1;entryX=1;entryY=0.5;', pts=((705, 915),))
    out(dg, 'state_service_request')


def state_sos_alert():
    dg = Diagram()
    st = dg.vertex(285, 0, 30, 30, '', 'ellipse;html=1;shape=startState;fillColor=#000000;strokeColor=#000000;')
    a = _state(dg, 215, 90, 'Active', 'Alert sent<br>Helpers notified')
    rs = _state(dg, 40, 270, 'Resolved', 'Emergency handled')
    cn = _state(dg, 390, 270, 'Cancelled', 'Elderly user is safe')
    end = dg.vertex(285, 420, 30, 30, '', 'ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;')
    dg.edge(st, a, 'Elderly User holds SOS for 3 seconds', TR)
    dg.edge(a, rs, 'Caregiver or family member<br>marks as handled', TR + 'exitX=0;exitY=0.5;entryX=0.5;entryY=0;')
    dg.edge(a, cn, 'Elderly User<br>cancels alert', TR + 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;')
    dg.edge(rs, end, '', TR + 'exitX=0.5;exitY=1;entryX=0;entryY=0.5;')
    dg.edge(cn, end, '', TR + 'exitX=0.5;exitY=1;entryX=1;entryY=0.5;')
    out(dg, 'state_sos_alert')


if __name__ == '__main__':
    use_case_diagram(); context_diagram(); domain_model(); state_service_request(); state_sos_alert()
    print('done')
