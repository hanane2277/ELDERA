# Code booklet: the source code of ELDERA (back end, database, Android app), one section per file with line numbers.
#   python code_booklet.py <out.docx>
import os, subprocess, sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
GROUPS = [('Database (MySQL)', 'database/init', ('.sql',)),
          ('Back end (Node.js, Express, Socket.IO)', 'backend/src', ('.js',)),
          ('Android application (Kotlin, Jetpack Compose)', 'android/app/src/main', ('.kt', 'AndroidManifest.xml'))]

files = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(1.6); s.top_margin = s.bottom_margin = Cm(1.5)
d.styles['Normal'].font.name = 'Calibri'; d.styles['Normal'].font.size = Pt(10)
# page numbers in the footer
fp = d.sections[0].footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for kind, text in (('begin', None), (None, 'PAGE'), ('end', None)):
    r = fp.add_run()
    if kind:
        e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), kind); r._r.append(e)
    else:
        e = OxmlElement('w:instrText'); e.text = text; r._r.append(e)

p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\n\n\nELDERA\n'); r.bold = True; r.font.size = Pt(34); r.font.color.rgb = RGBColor(0x30, 0x47, 0x11)
p.add_run('Smart Elderly Care System Using AI\n\n').font.size = Pt(16)
r = p.add_run('CODE BOOKLET\n\n'); r.bold = True; r.font.size = Pt(22)
p.add_run('Version 1.0.4  |  December 2026\n\nHanane Mohsen Molla Mirzaie (QIU231SECJ005)\nSupervisor: Mr. Sasan Sarbast\n'
          'Faculty of Computing, Universiti Teknologi Malaysia')
d.add_page_break()

selected = []
for title, folder, ends in GROUPS:
    fs = sorted(f for f in files if f.startswith(folder + '/') and f.endswith(ends))
    selected.append((title, folder, fs))
d.add_heading('Contents', 1)
total = 0
for k, (title, folder, fs) in enumerate(selected, 1):
    n = sum(sum(1 for _ in open(os.path.join(ROOT, f), encoding='utf-8')) for f in fs); total += n
    d.add_paragraph(f'{k}. {title}: {len(fs)} files, {n} lines (folder {folder})')
d.add_paragraph(f'Total: {total} lines. Configuration, build scripts, tests and resources (images, layouts) are in the '
                'source code archive (ELDERA_source_code.zip) and are not printed here.')
d.add_paragraph('Each file starts with its path; the numbers on the left are line numbers.')

for k, (title, folder, fs) in enumerate(selected, 1):
    d.add_page_break(); d.add_heading(f'{k}. {title}', 1)
    for f in fs:
        h = d.add_paragraph(); r = h.add_run(f); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0x30, 0x47, 0x11)
        sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), 'E8F4DC'); h._p.get_or_add_pPr().append(sh)
        h.paragraph_format.keep_with_next = True; h.paragraph_format.space_before = Pt(8)
        lines = open(os.path.join(ROOT, f), encoding='utf-8').read().rstrip('\n').split('\n')
        p = d.add_paragraph(); p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.0
        w = len(str(len(lines)))
        for i, line in enumerate(lines, 1):
            if i > 1:
                p.add_run().add_break()
            r = p.add_run(f'{i:>{w}}  {line.expandtabs(4)}'); r.font.name = 'Consolas'; r.font.size = Pt(7.5)
            r._r.get_or_add_rPr().get_or_add_rFonts().set(qn('w:hAnsi'), 'Consolas')
d.save(sys.argv[1]); print('saved', total, 'lines')
