# Writes the FYP2 documents ON TOP OF the FYP2 template files (SRS-template.docx, SDD-template.docx, converted from the
# .doc templates in templates_FYP2), so the cover, revision page, margins, footer, styles, fonts and sizes are the template's:
#   section titles  : style Title, Arial 16 bold (blue rule under it)
#   sub-headings    : Arial 12 bold, line spacing 1.5
#   body text       : Arial 12, justified, line spacing 1.5
#   captions        : Arial Narrow 11 bold, centred
#   table text      : Arial 12 (header bold)
# The template's instructions (red notes) are removed; the template's front matter is filled in.
import copy, io, os
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm
from PIL import Image

BODY, CAPTION = 'Arial', 'Arial Narrow'


def set_run(r, font=BODY, size=12, bold=None, italic=None):
    r.font.name = font
    rpr = r._r.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), font)
    r.font.size = Pt(size)
    if bold is not None: r.bold = bold
    if italic is not None: r.italic = italic
    return r


def _outline(p, level):
    ppr = p._p.get_or_add_pPr()
    o = OxmlElement('w:outlineLvl'); o.set(qn('w:val'), str(level)); ppr.append(o)


def _shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill)
    tcpr.append(shd)


def _field(paragraph, code, placeholder=''):
    for kind, val in (('begin', None), ('instr', code), ('separate', None), ('text', placeholder), ('end', None)):
        r = paragraph.add_run()
        if kind == 'instr':
            t = OxmlElement('w:instrText'); t.set(qn('xml:space'), 'preserve'); t.text = val; r._r.append(t)
        elif kind == 'text':
            r.text = val
        else:
            f = OxmlElement('w:fldChar'); f.set(qn('w:fldCharType'), kind); r._r.append(f)
        set_run(r)


class SrsDoc:
    def __init__(self, template):
        self.d = Document(template)
        self.h1n = self.fig = self.tab = 0
        self.missing = []
        body = self.d.element.body
        # remove the template's body (instructions) from "Introduction" to the end; keep the last section properties
        start = None
        for el in list(body):
            if el.tag == qn('w:p') and ''.join(t.text or '' for t in el.iter(qn('w:t'))).strip() == 'Introduction':
                start = el; break
        remove = False
        for el in list(body):
            if el is start: remove = True
            if remove and el.tag != qn('w:sectPr'):
                body.remove(el)

    # ------------------------------------------------------------------ front matter (cover, revision page, TOC)
    def _find(self, text, startswith=False):
        for p in self.d.paragraphs:
            t = p.text.strip()
            if t == text or (startswith and t.startswith(text)):
                return p
        raise KeyError(text)

    def replace(self, old, lines, startswith=False, bullets=False):
        """Puts lines in place of the template paragraph `old`, with the same paragraph and run formatting."""
        p = self._find(old, startswith)
        lines = [lines] if isinstance(lines, str) else lines
        proto = copy.deepcopy(p._p)
        prev = None
        for i, line in enumerate(lines):
            el = p._p if i == 0 else copy.deepcopy(proto)
            if i:
                prev.addnext(el)
            runs = el.findall(qn('w:r'))
            for r in runs[1:]:
                el.remove(r)
            ts = runs[0].findall(qn('w:t'))
            for t in ts[1:]:
                runs[0].remove(t)
            ts[0].text = ('•  ' if bullets else '') + line
            ts[0].set(qn('xml:space'), 'preserve')
            prev = el

    def fill_table(self, header_text, rows, widths=None):
        """Fills the template table whose first cell is header_text (e.g. the Version Control History table)."""
        for t in self.d.tables:
            if t.cell(0, 0).text.strip() == header_text:
                if widths:
                    grid = t._tbl.tblGrid
                    for gc, w in zip(grid.findall(qn('w:gridCol')), widths):
                        gc.set(qn('w:w'), str(int(w * 567)))
                proto = copy.deepcopy(t.rows[1]._tr)
                for r in list(t.rows)[1:]:
                    t._tbl.remove(r._tr)
                for values in rows:
                    tr = copy.deepcopy(proto); t._tbl.append(tr)
                    row = t.rows[-1]
                    for c, v in zip(row.cells, values):
                        for extra in c.paragraphs[1:]:
                            extra._p.getparent().remove(extra._p)
                        para = c.paragraphs[0]
                        for r in para.runs[1:]:
                            r._r.getparent().remove(r._r)
                        if para.runs: para.runs[0].text = v
                        else: set_run(para.add_run(v))
                if widths:
                    for row in t.rows:
                        for c, w in zip(row.cells, widths): c.width = Cm(w)
                        trpr = row._tr.get_or_add_trPr()
                        cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trpr.append(cs)
                for row in list(t.rows)[:-1]:
                    for c in row.cells:
                        for para in c.paragraphs: para.paragraph_format.keep_with_next = True
                self._find('Version Control History', startswith=True).paragraph_format.keep_with_next = True
                return
        raise KeyError(header_text)

    def toc(self):
        """Replaces the template's typed table of contents with an automatic one (updated by Word in finish.ps1)."""
        title = self._find('Table of Contents')
        el = title._p.getnext()
        while el is not None and el.tag != qn('w:tbl'):
            el = el.getnext()
        p = self.d.add_paragraph()
        _field(p, 'TOC \\o "1-4" \\h \\z \\u', 'Right-click and choose Update Field.')
        el.addprevious(p._p)
        nxt = el.getnext()
        el.getparent().remove(el)
        if nxt is not None and ''.join(t.text or '' for t in nxt.iter(qn('w:t'))).strip().startswith('Appendices'):
            nxt.getparent().remove(nxt)

    # ------------------------------------------------------------------ body
    def _para(self, align='justify', line=1.5, after=6, before=0):
        para = self.d.add_paragraph()
        para.alignment = {'justify': WD_ALIGN_PARAGRAPH.JUSTIFY, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                          'left': WD_ALIGN_PARAGRAPH.LEFT}[align]
        pf = para.paragraph_format
        pf.line_spacing, pf.space_after, pf.space_before = line, Pt(after), Pt(before)
        return para

    def _runs(self, para, text, bold=False, italic=False, size=12, font=BODY):
        for i, part in enumerate(text.split('**')):
            if part:
                set_run(para.add_run(part), font, size, bold or (i % 2 == 1), italic)
        return para

    def p(self, text='', bold=False, italic=False, align='justify', size=12, after=6, keep=False):
        para = self._runs(self._para(align, after=after), text, bold, italic, size)
        if keep: para.paragraph_format.keep_with_next = True
        return para

    def label(self, text):
        return self.p(text, bold=True, align='left', keep=True, after=3)

    def bullets(self, items):
        for it in items:
            para = self._para(after=3)
            pf = para.paragraph_format
            pf.left_indent, pf.first_line_indent = Cm(1.0), Cm(-0.5)
            set_run(para.add_run('•\t'))
            pf.tab_stops.add_tab_stop(Cm(1.0))
            self._runs(para, it)

    def h1(self, text, number=True, newpage=True):
        if number:
            self.h1n += 1; self.fig = 0; self.tab = 0
            text = f'{self.h1n}. {text}'
        para = self.d.add_paragraph(style='Title')
        if newpage: para.paragraph_format.page_break_before = True
        set_run(para.add_run(text), BODY, 16, True)
        _outline(para, 0)
        return para

    def h(self, level, text):
        para = self._para(align='left', before=10, after=4)
        para.paragraph_format.keep_with_next = True
        set_run(para.add_run(text), BODY, 12, True)
        _outline(para, level - 1)
        return para

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ------------------------------------------------------------------ captions
    def _caption(self, text, after=10):
        para = self._para('center', line=1.0, after=after)
        set_run(para.add_run(text), CAPTION, 11, True)
        return para

    def table_caption(self, text):
        self.tab += 1
        self._caption(f'Table {self.h1n}.{self.tab}: {text}', after=4).paragraph_format.keep_with_next = True

    def figure_caption(self, text):
        self.fig += 1
        self._caption(f'Figure {self.h1n}.{self.fig}: {text}')

    # ------------------------------------------------------------------ tables
    def table(self, rows, widths, header=True, size=12, first_col_bold=False):
        t = self.d.add_table(rows=len(rows), cols=len(widths))
        t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = t.cell(i, j); c.width = Cm(widths[j])
                lines = val if isinstance(val, list) else [val]
                for k, line in enumerate(lines):
                    para = c.paragraphs[0] if k == 0 else c.add_paragraph()
                    para.paragraph_format.space_after = Pt(2)
                    para.paragraph_format.line_spacing = 1.0
                    self._runs(para, line, bold=(header and i == 0) or (first_col_bold and j == 0), size=size)
                if header and i == 0: _shade(c, 'D9D9D9')
        for i, row in enumerate(t.rows):
            trpr = row._tr.get_or_add_trPr()
            cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trpr.append(cs)
            if header and i == 0:
                th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true'); trpr.append(th)
            if len(rows) <= 12 and i < len(rows) - 1:
                for c in row.cells:
                    for para in c.paragraphs: para.paragraph_format.keep_with_next = True
        self._para(after=2)
        return t

    def uc_table(self, uc):
        rows = [['Use Case ID', uc['id']], ['Use Case Name', uc['name']], ['Actor(s)', uc['actors']],
                ['Description (User Story)', uc['story']],
                ['Pre-condition(s)', uc['pre']], ['Post-condition(s)', uc['post']],
                ['Acceptance Criteria(s)', [f'AC{i:02d}. {s}' for i, s in enumerate(uc.get('ac', []), 1)] or ['-']],
                ['Normal Flow(s) - NF', [f'{i}. {s}' for i, s in enumerate(uc['nf'], 1)]],
                ['Alternative Flow(s) - AF', [f'AF{i}. {s}' for i, s in enumerate(uc['af'], 1)] or ['None.']],
                ['Exception Flow(s) - EF', [f'EF{i}. {s}' for i, s in enumerate(uc['ef'], 1)] or ['None.']]]
        return self.table(rows, [4.0, 12.0], header=False, first_col_bold=True)

    # ------------------------------------------------------------------ figures
    def image(self, data_or_path, max_w=15.9, max_h=21.0):
        stream = io.BytesIO(data_or_path) if isinstance(data_or_path, (bytes, bytearray)) else open(data_or_path, 'rb')
        w, h = Image.open(stream).size; stream.seek(0)
        para = self._para('center', line=1.0, after=2)
        para.paragraph_format.keep_with_next = True
        para.add_run().add_picture(stream, width=Cm(min(max_w, max_h * w / h)))

    def figure(self, src, caption, max_w=15.9, max_h=21.0):
        if isinstance(src, (bytes, bytearray)) or os.path.exists(src):
            self.image(src, max_w, max_h)
        else:
            self.missing.append(src)
            self.p(f'[Diagram to be inserted: {os.path.basename(src)}]', italic=True, align='center')
        self.figure_caption(caption)

    def image_grid(self, items, cols=3, height_cm=9.0):
        width = 16.0 / cols
        for r0 in range(0, len(items), cols):
            row = items[r0:r0 + cols]
            t = self.d.add_table(rows=2, cols=cols)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for j, (path, caption) in enumerate(row):
                w, h = Image.open(path).size
                c = t.cell(0, j); c.width = Cm(width)
                p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(path, width=Cm(min(width - 0.4, height_cm * w / h)))
                self.fig += 1
                cp = t.cell(1, j).paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_run(cp.add_run(f'Figure {self.h1n}.{self.fig}: {caption}'), CAPTION, 11, True)
            for rr in t.rows:
                trpr = rr._tr.get_or_add_trPr()
                cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trpr.append(cs)
            self._para(after=2)

    def save(self, path):
        self.d.save(path)
