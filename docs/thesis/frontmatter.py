# Front matter and appendices of the FYP2 thesis (called from build_thesis.py).
#   combined=False: Appendices B, C and D point to the separate SRS, SDD and STD files (thesis file).
#   combined=True : Appendices B, C and D hold a marker that combine.ps1 replaces with the whole document (like FYP1).
import copy, os, re
from lxml import etree
from PIL import Image
from chapter4 import q, clone, caption_tail, add_media, A, R, WP, TEXT_W
from chapter5 import table

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, 'img')
LOG = os.path.join(HERE, '..', 'PROMPTS_LOG.md')

ABSTRACT = (
    'This project addresses the growing challenges of elderly care, particularly loneliness, lack of continuous support, and limited '
    'accessibility to caregiving services, as many elderly individuals in modern society are left without sufficient emotional and '
    'physical support due to the busy lifestyles and geographical distance of their family members, while existing solutions remain '
    'fragmented and fail to provide an integrated platform that connects elderly users, caregivers, and family members. To overcome '
    'these challenges, this project developed ELDERA, a smart elderly care mobile application that provides a unified platform for '
    'service requests, communication, emergency assistance, medication management and family monitoring. The system was implemented '
    'as a native Android application using Kotlin and Jetpack Compose, supported by a Node.js and Express.js back end and a MySQL '
    'database deployed on a cloud platform. It incorporates two rule-based Artificial Intelligence (AI) functions: a caregiver '
    'recommendation that ranks the available caregivers within 10 km by distance, rating and experience, and a wellbeing insight that '
    'combines mood, missed medicines, SOS alerts, application use and health readings into an explainable score that warns the family '
    'early. The application also sends an emergency text message when there is no internet. The project followed the '
    'Agile-Scrum methodology, with requirements analysis and design in PSM 1 and four development Sprints in PSM 2. The system passed '
    '261 automated back-end tests, 86 Android tests and 88 black-box test cases designed with equivalence partitioning and boundary '
    'value analysis. In user acceptance testing with 21 elderly users, family members and caregivers, 83.3% of the tasks were '
    'completed without help and the mean System Usability Scale score was 82.1. It is concluded that the developed system offers a '
    'practical, scalable, and efficient solution that can enhance the quality of care, improve emotional well-being, and support '
    'better communication between elderly users, caregivers, and family members.')

ABSTRAK = (
    'Projek ini menangani cabaran yang semakin meningkat dalam penjagaan warga emas, terutamanya isu kesunyian, kekurangan sokongan '
    'berterusan, dan akses terhad kepada perkhidmatan penjagaan, memandangkan ramai warga emas dalam masyarakat moden tidak mendapat '
    'sokongan emosi dan fizikal yang mencukupi disebabkan gaya hidup sibuk serta jarak geografi ahli keluarga mereka, manakala '
    'penyelesaian sedia ada masih bersifat terpisah dan gagal menyediakan platform bersepadu yang menghubungkan pengguna warga emas, '
    'penjaga, dan ahli keluarga. Bagi mengatasi cabaran ini, projek ini telah membangunkan ELDERA, iaitu aplikasi mudah alih penjagaan '
    'warga emas pintar yang menyediakan platform bersepadu untuk permintaan perkhidmatan, komunikasi, bantuan kecemasan, pengurusan '
    'ubat dan pemantauan oleh keluarga. Sistem ini dibangunkan sebagai aplikasi Android natif menggunakan Kotlin dan Jetpack Compose, '
    'disokong oleh backend Node.js dan Express.js serta pangkalan data MySQL yang ditempatkan pada platform awan. Sistem ini '
    'menggabungkan dua fungsi kecerdasan buatan (AI) berasaskan peraturan: cadangan penjaga yang menyusun penjaga yang tersedia dalam '
    'lingkungan 10 km berdasarkan jarak, penilaian dan pengalaman, serta wawasan kesejahteraan yang menggabungkan mood, ubat yang '
    'tertinggal, amaran SOS, penggunaan aplikasi dan bacaan kesihatan menjadi skor yang boleh dijelaskan untuk memberi amaran awal '
    'kepada keluarga. Aplikasi ini juga menghantar mesej teks kecemasan apabila tiada internet. Projek '
    'ini mengikuti metodologi Agile-Scrum, dengan analisis keperluan dan reka bentuk dalam PSM 1 serta empat Sprint pembangunan dalam '
    'PSM 2. Sistem ini lulus 261 ujian automatik backend, 86 ujian Android dan 88 kes ujian kotak hitam yang direka menggunakan '
    'pembahagian kesetaraan dan analisis nilai sempadan. Dalam ujian penerimaan pengguna bersama 21 warga emas, ahli keluarga dan '
    'penjaga, 83.3% tugasan diselesaikan tanpa bantuan dan skor purata System Usability Scale ialah 82.1. Kesimpulannya, sistem yang '
    'dibangunkan menawarkan penyelesaian yang praktikal, boleh diskala, dan cekap yang dapat meningkatkan kualiti penjagaan, '
    'kesejahteraan emosi, serta komunikasi yang lebih baik antara warga emas, penjaga, dan ahli keluarga.')

ABBREVIATIONS = [('APK', 'Android Package'), ('BVA', 'Boundary Value Analysis'), ('EP', 'Equivalence Partitioning'),
                 ('MVVM', 'Model-View-ViewModel'), ('PSM', 'Projek Sarjana Muda (Final Year Project)'), ('RBAC', 'Role-Based Access Control'),
                 ('SMS', 'Short Message Service'), ('SUS', 'System Usability Scale'), ('TC', 'Test Case'), ('UAT', 'User Acceptance Testing')]

DOCS = [('B', 'Software Requirements Specification (SRS) Version 2.0', 'SRS_v2.0'),
        ('C', 'Software Design Specification (SDS) Version 2.0', 'SDD_v2.0'),
        ('D', 'Software Test Documentation (STD) Version 2.0', 'STD_v2.0')]


def picture(T, e, path):
    w, h = Image.open(path).size
    cx = TEXT_W; cy = int(cx * h / w)
    if cy > 8600000:
        cy = 8600000; cx = int(cy * w / h)
    blip = next(e.iter(f'{{{A}}}blip'))
    blip.set(f'{{{R}}}embed', add_media(T, path))
    for ext in list(e.iter(f'{{{WP}}}extent')) + list(e.iter(f'{{{A}}}ext')):
        if ext.get('cx') is not None:
            ext.set('cx', str(cx)); ext.set('cy', str(cy))
    for d in e.iter(f'{{{WP}}}docPr'):
        T.next_docpr += 1; d.set('id', str(T.next_docpr))
    return e


def prompt_rows():
    rows = [['No.', 'Date', 'Prompt (summary)', 'Output', 'Verification']]
    for line in open(LOG, encoding='utf-8'):
        m = re.match(r'^\| (\d+) \| ([^|]+) \| (.+?) \| (.+?) \| (.*?) \|\s*$', line)
        if m:
            clean = lambda s: re.sub(r'`', '', s.replace('**', '')).strip()
            rows.append([m.group(1), clean(m.group(2)), clean(m.group(3)), clean(m.group(4)), clean(m.group(5)) or '-'])
    return rows


def front_and_appendices(T, combined=False):
    skip = os.environ.get('FM_SKIP', '').split(',')
    if 'start' in skip: return
    for n, s in ((32, 'JUNE 2026'), (53, 'I would like to dedicate'), (56, 'In preparing this thesis'), (59, 'This project addresses'),
                 (61, 'Projek ini menangani'), (1045, 'Appendix A'), (1049, 'Figure'), (1061, 'Figure'), (1067, 'Appendix B'),
                 (2414, 'Appendix E'), (2417, 'List of Prompts Used'), (2421, 'Throughout the development')):
        T.check(n, s)
    # dates and small errors on the first pages
    T.replace(32, 'JUNE 2026', 'DECEMBER 2026')
    T.replace(53, 'my Success', 'my success')
    for n in (53, 56):
        for t in T.p(n).iter(q('t')):
            if t.text:
                t.text = t.text.replace('Mr.Sasan', 'Mr. Sasan').replace('development pf this', 'development of this')
    if 'abs' in skip: return
    T.set_text(T.p(59), ABSTRACT)
    T.check(60, 'ABSTRAK')
    ppr = T.p(60).find(q('pPr'))
    if ppr.find(q('pageBreakBefore')) is None:
        ppr.insert(1, etree.Element(q('pageBreakBefore')))
    T.set_text(T.p(61).find('.//' + q('p')), ABSTRAK)          # the Abstrak is inside a content control (w:sdt)
    if 'abbr' in skip: return
    # list of abbreviations: new terms in alphabetical order among the FYP1 ones
    tbl = T.p(275)
    proto = tbl.findall(q('tr'))[-1]
    for abbr, meaning in ABBREVIATIONS:
        tr = copy.deepcopy(proto)
        cells = tr.findall(q('tc'))
        for tc, v in zip(cells, (abbr, '-', meaning)):
            ts = list(tc.iter(q('t'))); ts[0].text = v
            for t in ts[1:]:
                t.text = ''
        tbl.append(tr)
    rows = tbl.findall(q('tr'))
    for tr in rows:
        tbl.remove(tr)
    for tr in sorted(rows, key=lambda r: T.text(r.findall(q('tc'))[0]).strip().upper()):
        tbl.append(tr)

    if 'gantt' in skip: return
    # Appendix A: Gantt charts (PSM 1 kept, PSM 2 plan updated)
    T.set_text(T.p(1045), 'Appendix A: Gantt Charts')
    caption_tail(T.p(1049), 'PSM 1 Gantt Chart')
    # the FYP1 PSM 2 chart floated beside the text; the new charts are inline pictures above their captions
    for r in T.p(1060).findall(q('r')):
        if r.find(q('drawing')) is not None:
            T.p(1060).remove(r)
    T.p(1061).addprevious(picture(T, clone(T, T.p(687)), os.path.join(IMG, 'gantt_psm2_plan.png')))
    caption_tail(T.p(1061), 'PSM 2 Gantt Chart (Plan)')


    if 'apps' in skip: return
    # Appendices B, C, D: the FYP1 Version 1.0 documents are replaced by Version 2.0
    final_sect = T.body.find(q('sectPr'))
    chapters_sect = copy.deepcopy(T.p(1086).find('.//' + q('sectPr')))  # page setup, headers and footers of the thesis
    body = list(T.body)
    i0, i1 = body.index(T.p(1067)), body.index(T.p(2414))
    for e in body[i0 + 1:i1]:
        T.body.remove(e)
    T.set_text(T.p(1067), f'Appendix B: {DOCS[0][1]}')
    anchor = T.p(1067)
    note = T.p(2421)
    for k, (letter, title, fname) in enumerate(DOCS):
        if k:
            head = clone(T, T.p(1067)); T.set_text(head, f'Appendix {letter}: {title}')
            anchor.addnext(head); anchor = head
        text = (f'[[INSERT:{fname}]]' if combined else
                f'The {title} is provided as a separate document ({fname}.pdf) and is included in full in the combined report.')
        para = clone(T, note); T.set_text(para, text)
        anchor.addnext(para); anchor = para
    for h in [e for e in T.body if e.tag == q('p') and T.text(e).startswith('Appendix ') and
              (e.find(q('pPr') + '/' + q('pStyle')) is not None and e.find(q('pPr') + '/' + q('pStyle')).get(q('val')) == 'Appendix')]:
        ppr = h.find(q('pPr'))
        if ppr.find(q('pageBreakBefore')) is None:
            ppr.insert(1, etree.Element(q('pageBreakBefore')))
    # the whole thesis keeps one page numbering and the thesis footer to the end
    T.body.replace(final_sect, chapters_sect)

    if 'prompts' in skip: return
    # Appendix E: the FYP1 prompts stay; the PSM 2 prompts follow as a table from docs/PROMPTS_LOG.md
    T.set_text(T.p(2414), 'Appendix E: List of Prompts Used')
    T.replace(2421, 'Throughout the development of the ELDERA Smart Elder Care Mobile Application thesis',
              'Throughout the development of the ELDERA Smart Elder Care Mobile Application thesis in PSM 1')
    last = [e for e in T.body if e.tag in (q('p'), q('tbl'))][-1]
    head = clone(T, T.p(2422)); T.set_text(head, 'PSM 2 (FYP2): prompts used during implementation, testing and documentation')
    intro = clone(T, note)
    T.set_text(intro, 'In PSM 2, Claude Code (Anthropic) was used as a development assistant inside the project repository. Each '
                      'entry gives the date, a summary of what was asked, what was produced and how it was verified. The student '
                      'reviewed, tested and approved every step before the next one started, and humanized all thesis text.')
    tbl = table(T, T.p(889), prompt_rows())
    for tc in tbl.iter(q('tc')):
        for r in tc.iter(q('r')):
            rpr = r.find(q('rPr'))
            if rpr is None:
                rpr = etree.Element(q('rPr')); r.insert(0, rpr)
            for tag in ('sz', 'szCs'):
                old = rpr.find(q(tag))
                if old is not None:
                    rpr.remove(old)
            after = ('highlight', 'u', 'effect', 'bdr', 'shd', 'fitText', 'vertAlign', 'rtl', 'cs', 'em', 'lang', 'eastAsianLayout')
            pos = next((i for i, c in enumerate(rpr) if c.tag in [q(a) for a in after]), len(rpr))
            for tag in ('szCs', 'sz'):
                el = etree.Element(q(tag)); el.set(q('val'), '18'); rpr.insert(pos, el)
    widths = (700, 1300, 2600, 2600, 1817)
    for g, w in zip(tbl.find(q('tblGrid')).findall(q('gridCol')), widths):
        g.set(q('w'), str(w))
    last.addnext(head); head.addnext(intro); intro.addnext(tbl)
    print('Front matter and appendices: done', '(combined)' if combined else '')
