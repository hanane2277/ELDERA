# Draws the slides of the ELDERA video (1920x1080 PNG) in the colours of the application's green theme.
#   python slides.py <out_dir>
import os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
DARK, LIME, TEXT, MUTED, CARD, PALE = '#304711', '#8ABF3B', '#1E2A12', '#55604A', '#F1F3EE', '#E8F4DC'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PNG = os.path.join(ROOT, 'srs', 'diagrams', 'png')
ICON = os.path.join(ROOT, 'branding', 'eldera_icon_art_window.png')
F = 'C:/Windows/Fonts/'


def font(size, bold=False):
    return ImageFont.truetype(F + ('segoeuib.ttf' if bold else 'segoeui.ttf'), size)


def base(title, part):
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    for x in range(W):  # header band: dark green to lime, title on the dark part only
        t = x / W; c = tuple(int(a + (b - a) * t ** 2) for a, b in zip((0x30, 0x47, 0x11), (0x8A, 0xBF, 0x3B)))
        d.line([(x, 0), (x, 150)], fill=c)
    d.text((80, 40), title, font=font(60, True), fill='white')
    d.text((80, H - 60), f'ELDERA  |  {part}', font=font(26), fill=MUTED)
    return im, d


def bullets(d, items, x=100, y=220, size=40, gap=26, width=1700):
    for it in items:
        lines, line = [], ''
        for w in it.split():
            if d.textlength(line + ' ' + w, font=font(size)) > width - 60:
                lines.append(line); line = w
            else:
                line = (line + ' ' + w).strip()
        lines.append(line)
        d.ellipse([x, y + size * 0.45, x + 18, y + size * 0.45 + 18], fill=LIME)
        for l in lines:
            d.text((x + 45, y), l, font=font(size), fill=TEXT); y += int(size * 1.3)
        y += gap
    return y


def paste(im, path, box):
    p = Image.open(path).convert('RGB'); p.thumbnail((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    x = box[0] + (box[2] - box[0] - p.width) // 2; y = box[1] + (box[3] - box[1] - p.height) // 2
    im.paste(p, (x, y)); ImageDraw.Draw(im).rectangle([x - 2, y - 2, x + p.width + 1, y + p.height + 1], outline='#DCE2D2', width=2)


def card(d, box, head, body, size=34):
    d.rounded_rectangle(box, 24, fill=CARD)
    d.text((box[0] + 30, box[1] + 25), head, font=font(size + 4, True), fill=DARK)
    y = box[1] + 25 + int(size * 1.6)
    for l in body:
        d.text((box[0] + 30, y), l, font=font(size), fill=TEXT); y += int(size * 1.35)


def title_slide(name, big, sub, lines):
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((0x30, 0x47, 0x11), (0x4A, 0x63, 0x1F))))
    if os.path.exists(ICON):
        ic = Image.open(ICON).convert('RGBA'); ic.thumbnail((300, 300)); im.paste(ic, (W // 2 - ic.width // 2, 120), ic)
    d.text((W // 2, 520), big, font=font(120, True), fill='white', anchor='mm')
    d.text((W // 2, 630), sub, font=font(46), fill=PALE, anchor='mm')
    y = 760
    for l in lines:
        d.text((W // 2, y), l, font=font(34), fill='white', anchor='mm'); y += 55
    return im


def make(out):
    os.makedirs(out, exist_ok=True)
    S = {}
    S['title'] = title_slide('title', 'ELDERA', 'Smart Elder Care Mobile Application',
                             ['Hanane Mohsen Molla Mirzaie  (QIU231SECJ005)', 'Supervisor: Mr. Sasan Sarbast',
                              'Final Year Project 2  |  December 2026'])
    im, d = base('The Problem', 'FYP1 summary')
    bullets(d, ['The number of older people is growing; their children often live far away for study or work',
                'Many older adults live alone and need help with medicines, emergencies, daily tasks and company',
                'Existing apps cover one need only: CareZone and MyTherapy (medicines), Papa (companionship), Honor (caregivers)',
                'Families have to use several apps; care information is spread across them'])
    S['problem'] = im
    im, d = base('Requirements Survey: Main Daily Challenges', 'FYP1 summary')
    data = [('Emergency response', 79.3), ('Managing medicines', 72.4), ('Transportation help', 65.5),
            ('Finding a good caregiver', 62.1), ('Contacting family', 58.6), ('Loneliness / isolation', 58.6)]
    y = 230
    for lab, v in data:
        d.text((100, y + 8), lab, font=font(38), fill=TEXT)
        d.rounded_rectangle([640, y, 640 + int(v * 13), y + 62], 12, fill=DARK if v > 70 else LIME)
        d.text((660 + int(v * 13), y + 8), f'{v} %', font=font(38, True), fill=TEXT); y += 105
    d.text((100, y + 20), 'Structured survey of elderly people, family members and caregivers (FYP1, Chapter 2).  '
           '59.1 % of previous app users were not satisfied.', font=font(30), fill=MUTED)
    S['survey'] = im
    im, d = base('Aim and Objectives', 'FYP1 summary')
    d.text((100, 200), 'Aim: one easy, complete mobile application for elderly care', font=font(44, True), fill=DARK)
    bullets(d, ['(i)  Elicit requirements from elderly people, families and caregivers',
                '(ii)  Design the application and its modules',
                '(iii)  Develop it with Kotlin, Node.js and MySQL, with a rule-based AI caregiver recommendation',
                '(iv)  Test it: functional testing and user acceptance testing'], y=310)
    S['objectives'] = im
    im, d = base('Scope: Four Users', 'FYP1 summary')
    cards = [('Elderly user', ['Requests services', 'Medicine reminders', 'SOS alert, mood check']),
             ('Family member', ['Follows a relative', 'Receives SOS alerts', 'Wellbeing and health']),
             ('Caregiver', ['Receives requests', 'Chats with the elderly', 'Sets availability']),
             ('Administrator', ['Approves caregivers', 'Manages users', 'Follows requests'])]
    for i, (h, b) in enumerate(cards):
        x = 80 + i * 445; card(d, [x, 230, x + 415, 700], h, b, size=40)
    d.text((100, 760), 'Role-based access control: each role sees only what it is allowed to see.', font=font(38), fill=TEXT)
    S['scope'] = im
    im, d = base('Methodology and Technology', 'FYP1 summary')
    card(d, [80, 220, 930, 900], 'Scrum', ['FYP1: requirements, product backlog,', 'sprint planning, design',
                                           'FYP2: development in sprints,', 'each with a review and a test'], size=44)
    card(d, [990, 220, 1840, 900], 'Technology', ['Android app: Kotlin, Jetpack Compose', 'Server: Node.js, Express, Socket.IO',
                                                'Database: MySQL', 'REST API with JWT login'], size=44)
    S['method'] = im
    im, d = base('Design (SRS and SDD)', 'FYP1 summary')
    paste(im, os.path.join(PNG, 'use_case_diagram.png'), (60, 180, 940, 990))
    paste(im, os.path.join(PNG, 'sdd_architecture.png'), (980, 180, 1860, 990))
    S['design'] = im
    im, d = base('Rule-Based AI Caregiver Recommendation', 'FYP1 summary')
    steps = [('1  Filter', 'approved caregivers who are free at the requested time'),
             ('2  Score', 'weighted score: distance (highest weight), rating, experience'),
             ('3  Rank', 'the best caregivers are shown first; the elderly user chooses')]
    y = 240
    for h, b in steps:
        d.rounded_rectangle([100, y, 1820, y + 170], 24, fill=CARD)
        d.text((140, y + 50), h, font=font(52, True), fill=DARK); d.text((560, y + 60), b, font=font(40), fill=TEXT); y += 210
    S['ai'] = im
    S['part2'] = title_slide('part2', 'Part 2', 'The ELDERA Application', ['Demonstration on Android'])
    im, d = base('Testing Results', 'FYP2')
    for i, (big, small) in enumerate([('56', 'functional test cases'), ('4 / 4', 'performance and security tests passed'),
                                      ('83.3 %', 'UAT tasks done without help (21 users)'), ('82.1', 'mean SUS usability score (average is 68)')]):
        x = 80 + (i % 2) * 900; y = 220 + (i // 2) * 390
        d.rounded_rectangle([x, y, x + 860, y + 350], 24, fill=CARD)
        d.text((x + 430, y + 130), big, font=font(110, True), fill=DARK, anchor='mm')
        d.text((x + 430, y + 260), small, font=font(36), fill=TEXT, anchor='mm')
    S['results'] = im
    S['thanks'] = title_slide('thanks', 'Thank you', 'ELDERA: care requests, medicines, emergency help and family support in one app',
                              ['Hanane Mohsen Molla Mirzaie', 'Supervisor: Mr. Sasan Sarbast'])
    for k, v in S.items():
        v.save(os.path.join(out, f'{k}.png'))
    print('slides:', len(S))


if __name__ == '__main__':
    make(sys.argv[1])
