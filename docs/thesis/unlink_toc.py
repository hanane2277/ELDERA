# Prepares SRS/SDD/STD v2.0 for insertion into the combined report (combine.ps1):
#  1. the table of contents becomes plain text (its page numbers are kept), so Word does not rebuild it from the whole report;
#  2. every style gets its own name (prefix "X_"), and paragraphs and tables without a style get the renamed Normal styles,
#     so Word does not replace them with the thesis styles of the same name (Normal, Table Grid, Title ...) when inserting.
#   python unlink_toc.py <in.docx> <out.docx>
import re, sys, zipfile
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: f'{{{W}}}{t}'
PREFIX = 'X'


def unlink(doc):
    depth, in_toc, toc_depth, removed, pending = 0, False, 0, 0, None
    for r in list(doc.iter(q('r'))):
        fc, it = r.find(q('fldChar')), r.find(q('instrText'))
        if fc is not None:
            kind = fc.get(q('fldCharType'))
            if kind == 'begin':
                depth += 1; pending = r
                if in_toc:
                    r.getparent().remove(r); removed += 1
            elif kind == 'separate':
                if in_toc:
                    r.getparent().remove(r); removed += 1
            elif kind == 'end':
                if in_toc:
                    r.getparent().remove(r); removed += 1
                    if depth == toc_depth:
                        in_toc = False
                depth -= 1
            continue
        if it is not None:
            if not in_toc and (it.text or '').strip().startswith('TOC'):
                in_toc, toc_depth = True, depth
                pending.getparent().remove(pending); removed += 1
            if in_toc:
                r.getparent().remove(r); removed += 1
    return removed


def rename_styles(parts, styles):
    ids = {s.get(q('styleId')) for s in styles.iter(q('style'))}
    defaults = {}
    for s in styles.iter(q('style')):
        if s.get(q('default')) == '1':
            defaults[s.get(q('type'))] = PREFIX + s.get(q('styleId'))
            del s.attrib[q('default')]
        s.set(q('styleId'), PREFIX + s.get(q('styleId')))
        name = s.find(q('name'))
        if name is not None:
            name.set(q('val'), PREFIX + ' ' + name.get(q('val')))
        for tag in ('basedOn', 'next', 'link'):
            for e in s.findall(q(tag)):
                if e.get(q('val')) in ids:
                    e.set(q('val'), PREFIX + e.get(q('val')))
    for root in parts:
        for tag in ('pStyle', 'rStyle', 'tblStyle'):
            for e in root.iter(q(tag)):
                if e.get(q('val')) in ids:
                    e.set(q('val'), PREFIX + e.get(q('val')))
        for p in root.iter(q('p')):                       # paragraphs that used the default style name it explicitly
            ppr = p.find(q('pPr'))
            if ppr is None:
                ppr = etree.Element(q('pPr')); p.insert(0, ppr)
            if ppr.find(q('pStyle')) is None and 'paragraph' in defaults:
                st = etree.Element(q('pStyle')); st.set(q('val'), defaults['paragraph']); ppr.insert(0, st)
        for t in root.iter(q('tbl')):
            tpr = t.find(q('tblPr'))
            if tpr is not None and tpr.find(q('tblStyle')) is None and 'table' in defaults:
                st = etree.Element(q('tblStyle')); st.set(q('val'), defaults['table']); tpr.insert(0, st)


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    z = zipfile.ZipFile(src)
    xml = {n: etree.fromstring(z.read(n)) for n in z.namelist()
           if re.match(r'word/(document|header\d*|footer\d*|numbering|styles)\.xml$', n)}
    n = unlink(xml['word/document.xml'])
    rename_styles([v for k, v in xml.items() if k != 'word/styles.xml'], xml['word/styles.xml'])
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as o:
        for item in z.infolist():
            data = (etree.tostring(xml[item.filename], xml_declaration=True, encoding='UTF-8', standalone=True)
                    if item.filename in xml else z.read(item.filename))
            o.writestr(item, data)
    print(out, 'TOC field runs removed:', n)
