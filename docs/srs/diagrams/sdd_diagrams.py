# Diagrams of SDD Version 2.0: architecture, component model, package diagrams, class diagrams, ERD, page navigation.
#   python sdd_diagrams.py [name ...]
import html, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from drawio_gen import Diagram, export_png, FONT, text_w
import schema
from sdd_model import MODULES

HERE = os.path.dirname(os.path.abspath(__file__))
ARROW = 'html=1;endArrow=classic;endFill=1;strokeColor=#000000;labelBackgroundColor=#FFFFFF;' + FONT
DEP = 'html=1;endArrow=open;endFill=0;dashed=1;strokeColor=#000000;labelBackgroundColor=#FFFFFF;' + FONT
ORTHO = 'edgeStyle=orthogonalEdgeStyle;rounded=0;'
BOX = 'rounded=0;whiteSpace=wrap;html=1;' + FONT
FRAME = 'rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fillColor=none;fontStyle=1;' + FONT
COMP = 'shape=component;align=left;spacingLeft=36;rounded=0;whiteSpace=wrap;html=1;' + FONT
PKG = 'shape=folder;fontStyle=1;spacingTop=10;tabWidth=110;tabHeight=18;tabPosition=left;html=1;whiteSpace=wrap;verticalAlign=top;align=left;spacingLeft=8;' + FONT
CLS = 'rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=6;' + FONT


def out(dg, name):
    src = os.path.join(HERE, 'drawio', f'{name}.drawio')
    dg.save(src)
    export_png(src, os.path.join(HERE, 'png', f'{name}.png'))


# ------------------------------------------------------------------ architecture (layers)
def architecture():
    dg = Diagram()
    lay = [('Presentation Layer (Android, Kotlin, Jetpack Compose)', ['Screens (Compose UI)', 'ViewModels (MVVM, StateFlow)', 'Repositories', 'Retrofit API client / Socket.IO client']),
           ('Business Logic Layer (Node.js 24, Express 5)', ['Routes + validation (zod) + JWT / RBAC middleware', 'Services (business rules)', 'Recommendation engine / Wellbeing model', 'Notifier, Socket.IO hub, scheduled jobs']),
           ('Data Layer (MySQL 8.4)', ['Repositories (parameterised SQL)', 'MySQL database (16 tables)'])]
    y = 10
    ids = []
    for title, parts in lay:
        dg.vertex(10, y, 760, 120, title, FRAME)
        row = []
        w = 700 / len(parts)
        for i, p in enumerate(parts):
            row.append(dg.vertex(40 + i * w, y + 40, w - 20, 60, p, BOX))
        ids.append(row)
        y += 170
    dg.edge(ids[0][3], ids[1][0], 'HTTPS (REST, JSON)<br>WebSocket (Socket.IO)', ARROW + 'startArrow=classic;')
    dg.edge(ids[1][1], ids[2][0], 'function calls', ARROW)
    dg.edge(ids[2][0], ids[2][1], 'SQL', ARROW)
    ext = dg.vertex(820, 10, 230, 460, 'External Services', FRAME)
    sms = dg.vertex(840, 50, 190, 60, 'Mobile network (SMS)', BOX)
    fcm = dg.vertex(840, 210, 190, 60, 'Firebase Cloud Messaging', BOX)
    mail = dg.vertex(840, 330, 190, 60, 'Brevo email API', BOX)
    dg.edge(ids[0][3], sms, 'offline SOS', ARROW + 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
    dg.edge(ids[1][3], fcm, 'push', ARROW + 'exitX=1;exitY=0.3;entryX=0;entryY=0.5;')
    dg.edge(ids[1][3], mail, 'reset code', ARROW + 'exitX=1;exitY=0.7;entryX=0;entryY=0.5;')
    dg.edge(fcm, ids[0][0], 'notification', ARROW + ORTHO + 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;', pts=((1070, 240), (1070, 0), (127, 0)))
    out(dg, 'sdd_architecture')


# ------------------------------------------------------------------ component model
def component_model():
    dg = Diagram()
    app = ['Authentication UI', 'Request & Recommendation UI', 'Caregiver UI', 'SOS UI + SMS fallback', 'Medication UI + Reminder scheduler',
           'Chat UI', 'Family & Wellbeing UI', 'Health & Mood UI', 'Admin UI', 'Notifications (FCM service)']
    be = ['Auth', 'Users', 'Requests + Recommendation', 'SOS', 'Medications', 'Chat', 'Family links + Overview', 'Mood + Health', 'Wellbeing model + job', 'Admin']
    fa = dg.vertex(10, 10, 780, 330, 'Android Mobile Client (ELDERA app)', FRAME)
    for i, a in enumerate(app):
        dg.vertex(30 + (i % 3) * 252, 50 + (i // 3) * 70, 235, 50, a, COMP)
    api = dg.vertex(250, 365, 300, 56, 'ElderaApi (Retrofit) + RealtimeClient<br><i>HTTPS / WebSocket</i>', COMP)
    fb = dg.vertex(10, 445, 780, 400, 'Backend Server (Node.js / Express)', FRAME)
    gw = dg.vertex(240, 480, 320, 46, 'REST API: routes, validation, JWT/RBAC', COMP)
    for i, b in enumerate(be):
        dg.vertex(30 + (i % 3) * 252, 550 + (i // 3) * 70, 235, 50, b, COMP)
    mail = dg.vertex(10, 900, 170, 50, 'Brevo email API', BOX)
    db = dg.vertex(230, 890, 240, 70, '<b>MySQL Database</b>', 'shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=12;' + FONT)
    hub = dg.vertex(510, 900, 140, 50, 'Notifier + Socket.IO hub', COMP)
    fcm = dg.vertex(680, 900, 140, 50, 'Firebase Cloud Messaging', BOX)
    dg.edge(fa, api, 'uses', DEP + 'exitX=0.5;exitY=1;entryX=0.5;entryY=0;')
    dg.edge(api, gw, '', ARROW + 'entryX=0.5;entryY=0;')
    dg.edge(fb, db, 'SQL', ARROW + 'exitX=0.45;exitY=1;entryX=0.5;entryY=0;')
    dg.edge(fb, mail, 'reset code', ARROW + 'exitX=0.11;exitY=1;entryX=0.5;entryY=0;')
    dg.edge(fb, hub, 'notify', ARROW + 'exitX=0.74;exitY=1;entryX=0.5;entryY=0;')
    dg.edge(hub, fcm, 'push', ARROW)
    dg.edge(fcm, fa, 'notification', ARROW + ORTHO + 'exitX=1;exitY=0.5;entryX=1;entryY=0.85;', pts=((840, 925), (840, 290)))
    dg.vertex(560, 355, 230, 70, 'Every UI component calls the backend through ElderaApi; every backend<br>component reaches the database through its repositories.', 'text;html=1;align=left;' + FONT + 'fontSize=10;')
    out(dg, 'sdd_component_model')


# ------------------------------------------------------------------ complete package diagram
def package_overview():
    dg = Diagram()
    android = [('ui.navigation', 'routes, ElderaNavHost'), ('ui.screens', 'auth, home, requests, care,|family, profile, admin'),
               ('ui.components / ui.theme', 'shared design A parts,|ElderaScaffold, theme'), ('util / di', 'location, SMS, speaker,|voice, AppContainer'),
               ('data.local', 'SessionStore, SessionManager'), ('data.repository', 'Auth, Profile, Request, Sos,|Medication, Chat, Family,|Mood, Health, Admin'),
               ('data.remote', 'ElderaApi, DTOs,|AuthInterceptor'), ('reminders / notify / realtime', 'alarms, notifications,|Socket.IO client')]
    backend = [('modules', 'auth, users, admin, requests,\nsos, medications, chat, family,\nmood, health, wellbeing'), ('middleware', 'authenticate, authorize,\nvalidate, errorHandler'),
               ('repositories', '12 repositories\n(SQL access)'), ('notifications / realtime', 'notifier, push,\nSocket.IO hub'), ('utils / config / db', 'jwt, password, mailer,\nenv, pool')]
    dg.vertex(10, 10, 1000, 330, 'Android Application (com.eldera.app)', PKG.replace('tabWidth=110', 'tabWidth=260') + 'fillColor=none;')
    a = {}
    for i, (n, c) in enumerate(android):
        a[n] = dg.vertex(30 + (i % 4) * 245, 60 + (i // 4) * 140, 195, 100, f'<b>{n}</b><br>{c.replace(chr(10), "<br>").replace('|', '<br>')}', PKG.replace('fontStyle=1;', ''))
    dg.vertex(10, 400, 1000, 210, 'Backend Server (backend/src)', PKG.replace('tabWidth=110', 'tabWidth=230') + 'fillColor=none;')
    b = {}
    for i, (n, c) in enumerate(backend):
        b[n] = dg.vertex(30 + i * 195, 450, 160, 120, f'<b>{n}</b><br>{c.replace(chr(10), "<br>").replace('|', '<br>')}', PKG.replace('fontStyle=1;', '').replace('tabWidth=110', 'tabWidth=90'))
    db = dg.vertex(380, 660, 240, 60, '<b>MySQL database</b>', 'shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=12;' + FONT)
    dg.edge(a['ui.navigation'], a['ui.screens'], '', DEP)
    dg.edge(a['ui.screens'], a['ui.components / ui.theme'], '', DEP)
    dg.edge(a['ui.screens'], a['data.repository'], '', DEP)
    dg.edge(a['data.repository'], a['data.local'], '', DEP)
    dg.edge(a['data.repository'], a['data.remote'], '', DEP)
    dg.edge(a['data.remote'], b['middleware'], 'HTTPS', DEP)
    dg.edge(b['middleware'], b['modules'], '', DEP)
    dg.edge(b['modules'], b['repositories'], '', DEP + ORTHO + 'exitX=0.5;exitY=1;entryX=0.5;entryY=1;', pts=((120, 595), (510, 595)))
    dg.edge(b['modules'], b['notifications / realtime'], '', DEP + ORTHO + 'exitX=0.5;exitY=1;entryX=0.5;entryY=1;', pts=((120, 602), (705, 602)))
    dg.edge(b['repositories'], db, 'SQL', DEP)
    out(dg, 'sdd_package_overview')


# ------------------------------------------------------------------ module package diagrams and class diagrams
def module_package(code, m):
    dg = Diagram()
    cols = [[('Android: ' + m['android_pkg'], m['android_ui']), ('Android: data.repository', m['android_repo']), ('Android: data.remote', ['ElderaApi'])],
            [('Backend: ' + m['backend_pkg'], m['backend_mod']), ('Backend: repositories', m['backend_repo'])]]
    ids = []
    for ci, col in enumerate(cols):
        y = 10
        for name, items in col:
            h = 50 + 16 * len(items)
            ids.append(dg.vertex(10 + ci * 380, y, 300, h, f'<b>{name}</b><br>' + '<br>'.join(items),
                                 PKG.replace('fontStyle=1;', '').replace('tabWidth=110', 'tabWidth=80')))
            y += h + 50
        if ci == 1:
            db = dg.vertex(10 + ci * 380 + 85, y, 130, 60, '<b>MySQL</b>', 'shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=12;' + FONT)
    dg.edge(ids[0], ids[1], 'uses', DEP)
    dg.edge(ids[1], ids[2], 'calls', DEP)
    dg.edge(ids[2], ids[3], 'HTTPS', DEP + ORTHO + 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;')
    dg.edge(ids[3], ids[4], 'uses', DEP)
    dg.edge(ids[4], db, 'SQL', DEP)
    out(dg, f'sdd_pkg_{code.lower()}')


def class_box(dg, x, y, name, stereo, attrs, methods, w=None):
    lines = [f'<div style="text-align:center">«{stereo}»<br><b>{html.escape(name)}</b></div><hr size="1">']
    lines.append('<br>'.join(html.escape(a) for a in attrs) if attrs else '&nbsp;')
    lines.append('<hr size="1">')
    lines.append('<br>'.join(html.escape(mm) for mm in methods))
    h = 60 + 15 * (len(attrs) or 1) + 15 * len(methods)
    w = w or max(170, max([text_w(s, 11) for s in [name] + attrs + methods]) + 20)
    return dg.vertex(x, y, w, h, ''.join(lines), CLS), w, h


def module_classes(code, m):
    dg = Diagram()
    y = 10
    groups = []
    for classes in (m['android_classes'], m['backend_classes']):
        ids = []
        for r in range(0, len(classes), 3):
            x, hmax = 10, 0
            for name, stereo, attrs, meths in classes[r:r + 3]:
                i, w, h = class_box(dg, x, y, name, stereo, attrs, meths, w=250)
                ids.append(i); x += 290; hmax = max(hmax, h)
            y += hmax + 50
        groups.append(ids)
        y += 30
    for ids in groups:
        for a, b in zip(ids, ids[1:]):
            dg.edge(a, b, '', DEP)
    dg.edge(groups[0][-1], groups[1][0], 'HTTPS / JSON', DEP)
    out(dg, f'sdd_cls_{code.lower()}')


# ------------------------------------------------------------------ ERD (crow's foot)
ERD_POS = {'users': (520, 330), 'password_reset': (60, 20), 'device_token': (300, 20), 'notification': (540, 20), 'chat_message': (800, 20),
           'family_link': (60, 330), 'mood_checkin': (60, 640), 'wellbeing_alert': (60, 860), 'health_reading': (300, 820),
           'sos_alert': (560, 900), 'medication': (840, 900), 'medication_schedule': (1100, 1000), 'medication_log': (1100, 720),
           'service_request': (1100, 160), 'caregiver_recommendation': (1420, 60), 'caregiver_rating': (1420, 470)}


def erd():
    dg = Diagram()
    T = schema.tables()
    ids = {}
    for t, (x, y) in ERD_POS.items():
        cols = T[t]['columns']
        lines = []
        for c in cols:
            tag = ' «PK»' if c['pk'] else (' «FK»' if c['fk'] else '')
            lines.append(f"{'● ' if c['pk'] else ''}{c['name']} : {c['type'].split('(')[0] if c['type'].startswith('ENUM') else c['type']}{tag}")
        w = max(text_w(l, 10) for l in lines + [t]) + 24
        h = 30 + 14.5 * len(lines)
        val = f'<div style="text-align:center"><b>{t}</b></div><hr size="1">' + '<br>'.join(html.escape(l) for l in lines)
        ids[t] = dg.vertex(x, y, w, h, val, CLS + 'fontSize=10;')
    # Spread the connections over the side of each table that faces the other table.
    geo = {t: (x, y) for t, (x, y) in ERD_POS.items()}
    links = []
    for t, d in T.items():
        for col, (rt, _) in d['fks'].items():
            links.append((rt, t, col, d))
    def side(a, b):
        (ax, ay), (bx, by) = geo[a], geo[b]
        if abs(bx - ax) >= abs(by - ay):
            return 'right' if bx > ax else 'left'
        return 'bottom' if by > ay else 'top'
    slots = {}
    for i, (rt, t, col, d) in enumerate(links):
        slots.setdefault((rt, side(rt, t)), []).append(i)
        slots.setdefault((t, side(t, rt)), []).append(i)
    def point(table, sd, i):
        lst = slots[(table, sd)]
        f = (lst.index(i) + 1) / (len(lst) + 1)
        return {'left': f'X=0;{{}}Y={f:.2f};', 'right': f'X=1;{{}}Y={f:.2f};', 'top': f'X={f:.2f};{{}}Y=0;', 'bottom': f'X={f:.2f};{{}}Y=1;'}[sd]
    for i, (rt, t, col, d) in enumerate(links):
        nullable = next(c['null'] for c in d['columns'] if c['name'] == col)
        uniq = next(c['unique'] for c in d['columns'] if c['name'] == col)
        end = 'ERzeroToOne' if uniq else 'ERzeroToMany'
        start = 'ERzeroToOne' if nullable else 'ERmandOne'
        ex = 'exit' + point(rt, side(rt, t), i).format('exit')
        en = 'entry' + point(t, side(t, rt), i).format('entry')
        dg.edge(ids[rt], ids[t], col, 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#000000;labelBackgroundColor=#FFFFFF;'
                f'startArrow={start};endArrow={end};startFill=0;endFill=0;' + ex + en + FONT + 'fontSize=9;')
    out(dg, 'sdd_erd')


# ------------------------------------------------------------------ page navigation
NAV = {
    'elderly': ('Elderly User Dashboard', [('Emergency SOS', ['Alert Status', 'Text message sent']), ('How do you feel today? (card)', []),
                                           ('Request Service / Companionship', ['Recommended caregivers', 'Request details', 'Rate the caregiver']),
                                           ('Medication', ['Medicine form', 'Reminder (full screen)']), ('My Health', ['Add reading']),
                                           ('Chat', ['Conversation']), ('My Requests', ['Request details']), ('My Family', []),
                                           ('My Profile', ['Edit Profile', 'Change Password']), ('Notifications', [])]),
    'caregiver': ('Caregiver Dashboard', [('Availability', []), ('New Requests', ['Request details (Accept / Decline)']),
                                          ('My Schedule', ['Request details (Start / Complete)', 'Medicines of the person', 'Health of the person']),
                                          ('Chat', ['Conversation']), ('Emergency alert', []), ('My Profile', ['Edit Profile', 'Change Password']), ('Notifications', [])]),
    'family': ('Family Dashboard', [('Relative\'s page', ['Wellbeing card', 'Update details', 'Medicines', 'Health readings']),
                                    ('Link relative', ['Waiting for answer']), ('Chat', ['Conversation']), ('Emergency alert', []),
                                    ('Rate the caregiver', []), ('My Profile', ['Edit Profile', 'Change Password']), ('Notifications', [])]),
    'admin': ('Administrator Panel', [('Users tab', ['User details (edit, deactivate, activate)']), ('Pending tab', ['Approve / Reject with reason']),
                                      ('Requests tab', ['Request details (read only)']), ('My Profile', ['Change Password'])]),
}


def navigation(role):
    dg = Diagram()
    home, items = NAV[role]
    W, H = 150, 52
    n = len(items)
    width = n * (W + 20)
    login = dg.vertex(width / 2 - W / 2, 0, W, 44, 'Splash / Login', BOX)
    hm = dg.vertex(width / 2 - W / 2, 90, W, H, home, BOX)
    dg.edge(login, hm, '', ARROW)
    for i, (name, subs) in enumerate(items):
        x = 10 + i * (W + 20)
        s = dg.vertex(x, 200, W, H, name, BOX)
        dg.edge(hm, s, '', ARROW + ORTHO + 'exitX=0.5;exitY=1;entryX=0.5;entryY=0;')
        prev = s
        for j, sub in enumerate(subs):
            c = dg.vertex(x, 290 + j * 90, W, H, sub, BOX)
            dg.edge(prev, c, '', ARROW)
            prev = c
    out(dg, f'sdd_nav_{role}')


if __name__ == '__main__':
    only = set(sys.argv[1:])
    run = lambda k: not only or k in only
    if run('arch'): architecture()
    if run('comp'): component_model()
    if run('pkg'): package_overview()
    if run('erd'): erd()
    if run('nav'):
        for r in NAV: navigation(r)
    if run('modules'):
        for code, m in MODULES.items():
            module_package(code, m); module_classes(code, m)
    print('done')
