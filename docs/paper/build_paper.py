# Builds the FYP2 short paper on the university's template (IEEE conference style, A4, two columns).
# The template's own styles number the headings (I, A), tables (TABLE I), figures (Fig. 1) and references ([1]).
#   python build_paper.py <template.docx (the .doc saved as .docx)> <output.docx> [paper_text | paper_text_v2]
import copy, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
import importlib
P = importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else 'paper_text')   # paper_text_v2 = the student's style

HERE = os.path.dirname(os.path.abspath(__file__))
DIAGRAMS = os.path.join(HERE, '..', 'srs', 'diagrams', 'png')
SHOTS = os.path.join(HERE, '..', 'screenshots')
COL_W = Cm(8.6)


def sus_chart(path):
    groups = ['Elderly users\n(n = 7)', 'Family members\n(n = 8)', 'Caregivers\n(n = 6)', 'All\n(n = 21)']
    values = [86.8, 81.9, 77.1, 82.1]
    fig, ax = plt.subplots(figsize=(3.4, 2.0), dpi=300)
    y = range(len(groups))[::-1]
    ax.barh(list(y), values, height=0.55, color='#2a78d6')
    ax.axvline(68, color='#52514e', linestyle='--', linewidth=1)
    ax.text(68, -0.75, 'average 68', fontsize=6.5, color='#52514e', ha='center', va='top')
    for yy, v in zip(y, values):
        ax.text(v + 1, yy, f'{v:.1f}', va='center', fontsize=7, color='#0b0b0b')
    ax.set_yticks(list(y)); ax.set_yticklabels(groups, fontsize=7)
    ax.set_xlim(0, 100); ax.set_xticks([0, 20, 40, 60, 80, 100]); ax.tick_params(axis='x', labelsize=7)
    ax.set_xlabel('Mean SUS score', fontsize=7)
    ax.set_ylim(-1.1, len(groups) - 0.5)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.grid(axis='x', color='#e6e5e1', linewidth=0.6); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def src(ref, tmp):
    kind, name = ref.split(':')
    if kind == 'diagrams':
        return os.path.join(DIAGRAMS, name + '.png')
    if kind == 'shots':
        return os.path.join(SHOTS, name + '.png')
    path = os.path.join(tmp, 'sus_chart.png'); sus_chart(path); return path


def borders(tbl):
    """IEEE look: lines above and below the table and under the header row."""
    tblPr = tbl._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for side in ('top', 'bottom', 'insideH'):
        e = OxmlElement(f'w:{side}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), '000000')
        b.append(e)
    tblPr.append(b)


def build(template, out):
    d = Document(template)
    body = d.element.body
    els = list(body)
    # title, author, affiliation, abstract, keywords
    def set_par(e, text, keep_runs=0):
        runs = e.findall(qn('w:r'))
        for r in runs[keep_runs + 1:]:
            e.remove(r)
        t = runs[keep_runs].find(qn('w:t'))
        t.text = text; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    set_par(els[1], P.TITLE)
    set_par(els[4], P.AUTHOR)
    # page headers: the template's placeholders (Author Name, Vol. XXX, pp-pp) are filled in
    for sec in d.sections:
        for h, text in ((sec.header, '	' + P.RUNNING_HEAD + '	'), (sec.first_page_header, P.FIRST_HEAD)):
            if h.is_linked_to_previous:
                continue
            for para in h.paragraphs:
                if para.runs and ('Author Name' in para.text or 'Innovative Computing' in para.text):
                    para.runs[0].text = text
                    for r in para.runs[1:]:
                        r.text = ''
    for e, text in zip((els[5], els[6], els[7]), P.AFFILIATION):
        set_par(e, text)
    set_par(els[11], P.ABSTRACT, keep_runs=3)
    set_par(els[12], 'Keywords—' + P.KEYWORDS)
    end = els[55]                                         # carries the end of the two-column section
    for e in els[13:55]:
        body.remove(e)
    for r in end.findall(qn('w:r')):
        end.remove(r)
    tmp = os.path.dirname(os.path.abspath(out))

    def put(el):
        end.addprevious(el)

    for item in P.BODY:
        kind = item[0]
        if kind in ('h1', 'h2'):
            p = d.add_paragraph(item[1], style='Heading 1' if kind == 'h1' else 'Heading 2'); put(p._p)
        elif kind == 'p':
            p = d.add_paragraph(item[1], style='Body Text'); put(p._p)
        elif kind == 'tbl':
            p = d.add_paragraph(item[1], style='table head'); put(p._p)
            rows = item[2]
            t = d.add_table(rows=len(rows), cols=len(rows[0]))
            t.alignment = 1
            borders(t)
            for i, row in enumerate(rows):
                for j, v in enumerate(row):
                    c = t.cell(i, j); c.text = ''
                    para = c.paragraphs[0]; para.style = d.styles['table col head' if i == 0 else 'table copy']
                    run = para.add_run(v)
                    if i == 0 or row[0] == 'Total':
                        run.bold = True
                    if j and i:
                        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(v) < 12 else WD_ALIGN_PARAGRAPH.LEFT
            put(t._tbl)
            sp = d.add_paragraph('', style='Body Text'); sp.paragraph_format.space_after = Pt(0); put(sp._p)
        elif kind == 'fig':
            caption, refs, mode = item[1], item[2], item[3]
            p = d.add_paragraph(style='Body Text'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0); p.paragraph_format.space_before = Pt(6)
            if mode == 'row':
                for k, r in enumerate(refs):
                    if k:
                        p.add_run(' ')
                    p.add_run().add_picture(src(r, tmp), width=Cm(2.75))
            else:
                p.add_run().add_picture(src(refs[0], tmp), width=COL_W)
            put(p._p)
            c = d.add_paragraph(caption, style='figure caption'); put(c._p)
    h = d.add_paragraph('References', style='Heading 1')
    h.paragraph_format.keep_with_next = True
    # the template's References heading is not numbered
    ppr = h._p.get_or_add_pPr(); num = OxmlElement('w:numPr'); il = OxmlElement('w:ilvl'); il.set(qn('w:val'), '0')
    ni = OxmlElement('w:numId'); ni.set(qn('w:val'), '0'); num.append(il); num.append(ni); ppr.insert(1, num)
    put(h._p)
    for ref in P.REFERENCES:
        p = d.add_paragraph(ref, style='references'); put(p._p)
    d.save(out)
    print('saved', out)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
