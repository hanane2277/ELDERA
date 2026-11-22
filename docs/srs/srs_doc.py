# Small helper around python-docx that gives the SRS the look of the PSM 1 SRS
# (Arial, blue rule under the section titles, plain grid tables, centred captions).
import io, os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from PIL import Image

FONT = 'Arial'
BLUE = RGBColor(0x1F, 0x49, 0x7D)


def _set_font(style_or_run, size=None, bold=None, color=None, italic=None):
    f = style_or_run.font
    f.name = FONT
    rpr = style_or_run.element.get_or_add_rPr() if hasattr(style_or_run.element, 'get_or_add_rPr') else style_or_run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts'); rpr.insert(0, rfonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(a), FONT)
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if color is not None: f.color.rgb = color


def _border(p, side='bottom', color='4F81BD', sz=8, space=4):
    ppr = p._p.get_or_add_pPr()
    pbdr = ppr.find(qn('w:pBdr'))
    if pbdr is None:
        pbdr = OxmlElement('w:pBdr'); ppr.append(pbdr)
    b = OxmlElement(f'w:{side}')
    for k, v in (('val', 'single'), ('sz', str(sz)), ('space', str(space)), ('color', color)):
        b.set(qn(f'w:{k}'), v)
    pbdr.append(b)


def _shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill)
    tcpr.append(shd)


def _field(paragraph, code, placeholder=''):
    r = paragraph.add_run()
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin'); r._r.append(b)
    r2 = paragraph.add_run()
    t = OxmlElement('w:instrText'); t.set(qn('xml:space'), 'preserve'); t.text = code; r2._r.append(t)
    r3 = paragraph.add_run()
    s = OxmlElement('w:fldChar'); s.set(qn('w:fldCharType'), 'separate'); r3._r.append(s)
    paragraph.add_run(placeholder)
    r4 = paragraph.add_run()
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end'); r4._r.append(e)


class SrsDoc:
    def __init__(self):
        self.d = Document()
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        for side in ('left_margin', 'right_margin'):
            setattr(sec, side, Cm(2.54))
        sec.top_margin, sec.bottom_margin = Cm(2.54), Cm(2.2)
        st = self.d.styles
        _set_font(st['Normal'], 10)
        pf = st['Normal'].paragraph_format
        pf.space_after, pf.line_spacing = Pt(6), 1.15
        for name, size, color, before, after in (('Heading 1', 14, BLUE, 0, 14), ('Heading 2', 11, None, 12, 6),
                                                 ('Heading 3', 10, None, 10, 4), ('Heading 4', 10, None, 10, 4)):
            s = st[name]
            _set_font(s, size, True, color or RGBColor(0, 0, 0), False)
            s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)
            s.paragraph_format.keep_with_next = True
        for name in ('List Bullet', 'List Number', 'Caption', 'Title'):
            _set_font(st[name], 10)
        self.h1n = 0
        self.fig = 0
        self.tab = 0
        self.missing = []
        self.in_body = False

    # ---------- page furniture ----------
    def footer_page_numbers(self, start_section):
        sec = self.d.sections[start_section]
        sec.footer.is_linked_to_previous = False
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _field(p, 'PAGE', '1')
        pg = sec._sectPr.find(qn('w:pgNumType'))
        if pg is None:
            pg = OxmlElement('w:pgNumType'); sec._sectPr.append(pg)
        pg.set(qn('w:start'), '1')

    def new_section(self):
        self.d.add_section(WD_SECTION.NEW_PAGE)

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---------- text ----------
    def p(self, text='', bold=False, italic=False, align='justify', size=None, after=None, keep=False):
        para = self.d.add_paragraph()
        para.alignment = {'justify': WD_ALIGN_PARAGRAPH.JUSTIFY, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                          'left': WD_ALIGN_PARAGRAPH.LEFT, 'right': WD_ALIGN_PARAGRAPH.RIGHT}[align]
        self._runs(para, text, bold, italic, size)
        if after is not None: para.paragraph_format.space_after = Pt(after)
        if keep: para.paragraph_format.keep_with_next = True
        return para

    def _runs(self, para, text, bold=False, italic=False, size=None):
        # **bold** segments inside text
        parts = text.split('**')
        for i, part in enumerate(parts):
            if not part: continue
            r = para.add_run(part)
            r.bold = bold or (i % 2 == 1)
            r.italic = italic
            if size: r.font.size = Pt(size)
        return para

    def label(self, text):
        return self.p(text, bold=True, align='left', keep=True, after=3)

    def bullets(self, items, style='List Bullet'):
        for it in items:
            para = self.d.add_paragraph(style=style)
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            para.paragraph_format.space_after = Pt(3)
            self._runs(para, it)

    def h1(self, text, number=True, newpage=True):
        if number:
            self.h1n += 1; self.fig = 0; self.tab = 0
            text = f'{self.h1n}. {text}'
        para = self.d.add_paragraph(style='Heading 1')
        if newpage: para.paragraph_format.page_break_before = True
        para.add_run(text)
        _border(para)
        return para

    def h(self, level, text):
        para = self.d.add_paragraph(style=f'Heading {level}')
        para.add_run(text)
        return para

    def title(self, text):
        # Title of the front pages (Revision Page, Table of Contents): not in the table of contents.
        para = self.d.add_paragraph()
        r = para.add_run(text); _set_font(r, 14, True, BLUE)
        _border(para)
        para.paragraph_format.space_after = Pt(12)
        return para

    def toc(self):
        para = self.d.add_paragraph()
        _field(para, 'TOC \\o "1-4" \\h \\z \\u', 'Right-click and choose Update Field to build the table of contents.')

    # ---------- captions ----------
    def table_caption(self, text):
        self.tab += 1
        cap = f'Table {self.h1n}.{self.tab}: {text}'
        para = self.p(cap, align='center', keep=True, after=4)
        return cap

    def figure_caption(self, text):
        self.fig += 1
        cap = f'Figure {self.h1n}.{self.fig}: {text}'
        self.p(cap, align='center', after=10)
        return cap

    # ---------- tables ----------
    def table(self, rows, widths, header=True, size=9, first_col_bold=False):
        t = self.d.add_table(rows=len(rows), cols=len(widths))
        t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = t.cell(i, j)
                c.width = Cm(widths[j])
                lines = val if isinstance(val, list) else [val]
                c.paragraphs[0].text = ''
                for k, line in enumerate(lines):
                    para = c.paragraphs[0] if k == 0 else c.add_paragraph()
                    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    para.paragraph_format.space_after = Pt(2)
                    para.paragraph_format.line_spacing = 1.0
                    bold = (header and i == 0) or (first_col_bold and j == 0)
                    self._runs(para, line, bold=bold, size=size)
                if header and i == 0: _shade(c, 'D9E2F3')
        if header:
            trpr = t.rows[0]._tr.get_or_add_trPr()
            th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true'); trpr.append(th)
        for i, row in enumerate(t.rows):
            # rows never split over two pages; short tables stay on one page with their caption
            trpr = row._tr.get_or_add_trPr()
            cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trpr.append(cs)
            if len(rows) <= 18 and i < len(rows) - 1:
                for c in row.cells:
                    for para in c.paragraphs:
                        para.paragraph_format.keep_with_next = True
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def uc_table(self, uc):
        rows = [['Use Case ID', uc['id']], ['Use Case Name', uc['name']], ['Actor(s)', uc['actors']],
                ['Description (User Story)', uc['story']],
                ['Acceptance Criteria(s)', [f"Precondition: {uc['pre']}", f"Postcondition: {uc['post']}"]],
                ['Normal Flow(s) - NF', [f'{i}. {s}' for i, s in enumerate(uc['nf'], 1)]],
                ['Alternative Flow(s) - AF', [f'AF{i}. {s}' for i, s in enumerate(uc['af'], 1)] or ['None.']],
                ['Exception Flow(s) - EF', [f'EF{i}. {s}' for i, s in enumerate(uc['ef'], 1)] or ['None.']]]
        return self.table(rows, [4.0, 12.0], header=False, first_col_bold=True)

    # ---------- figures ----------
    def image(self, data_or_path, max_w=15.5, max_h=21.0):
        if isinstance(data_or_path, (bytes, bytearray)):
            stream = io.BytesIO(data_or_path)
        else:
            stream = open(data_or_path, 'rb')
        im = Image.open(stream); w, h = im.size; stream.seek(0)
        # Fit the picture into the box max_w x max_h (cm), keeping its proportions.
        width = Cm(min(max_w, max_h * w / h))
        para = self.d.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.keep_with_next = True
        para.add_run().add_picture(stream, width=width)

    def figure(self, src, caption, max_w=15.5, max_h=21.0):
        """src: bytes (PSM 1 picture), a path to a PNG, or a path that does not exist yet (placeholder)."""
        if isinstance(src, (bytes, bytearray)) or os.path.exists(src):
            self.image(src, max_w, max_h)
        else:
            self.missing.append(src)
            t = self.d.add_table(rows=1, cols=1); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
            c = t.cell(0, 0); c.width = Cm(12)
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            self._runs(c.paragraphs[0], f'[Diagram to be inserted: {os.path.basename(src)}]', italic=True)
        return self.figure_caption(caption)

    def image_grid(self, items, cols=3, height_cm=9.5):
        """Pictures side by side (e.g. phone screenshots), each with its own numbered figure caption."""
        rows = [items[i:i + cols] for i in range(0, len(items), cols)]
        width = 16.0 / cols
        for row in rows:
            t = self.d.add_table(rows=2, cols=cols)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for j, (path, caption) in enumerate(row):
                im = Image.open(path); w, h = im.size
                c = t.cell(0, j); c.width = Cm(width)
                p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(path, width=Cm(min(width - 0.4, height_cm * w / h)))
                self.fig += 1
                cp = t.cell(1, j).paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                self._runs(cp, f'Figure {self.h1n}.{self.fig}: {caption}', size=9)
            for r in t.rows:
                trpr = r._tr.get_or_add_trPr()
                cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trpr.append(cs)
            for c in t.rows[0].cells:
                for para in c.paragraphs: para.paragraph_format.keep_with_next = True
            self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def save(self, path):
        self.d.save(path)
