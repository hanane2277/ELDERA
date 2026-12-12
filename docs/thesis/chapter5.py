# New Chapter 5 of the FYP2 thesis: Implementation and Testing (called from build_thesis.py).
# It is inserted after Chapter 4 and before the FYP1 "Conclusion" chapter, which becomes Chapter 6 (chapter numbers are fields).
# Look and spacing are copied from the Chapter 4 paragraphs; texts from ch5_text.CH5 with the humanized versions in ch5_final.H5.
import copy, os
from lxml import etree
from PIL import Image
from ch5_text import CH5
from ch5_final import H5
from chapter4 import q, clone, caption_tail, set_seq, cell_lines, add_media, A, R, WP, TEXT_W, MAX_H

SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'screenshots')
PHONE_H = 4300000          # EMU: height of one phone screenshot when three stand side by side


def picture(T, proto_par, files, side_by_side):
    """One paragraph per picture (stacked) or one paragraph with all pictures next to each other."""
    paths = [os.path.join(SHOTS, f + '.png') for f in files]
    sizes = [Image.open(p).size for p in paths]
    if side_by_side:
        n = len(paths)
        h = min(PHONE_H, min(int((TEXT_W / n - 150000) * hh / ww) for ww, hh in sizes))
        boxes = [[(int(h * ww / hh), h) for ww, hh in sizes]]
    else:
        boxes = [[(TEXT_W, int(TEXT_W * hh / ww))] for ww, hh in sizes]
        total = sum(b[0][1] for b in boxes)
        if total > MAX_H:
            k = MAX_H / total
            boxes = [[(int(w * k), int(hh * k)) for w, hh in b] for b in boxes]
    pars, i = [], 0
    for row in boxes:
        par = clone(T, proto_par)
        run = next(r for r in par.findall(q('r')) if r.find(q('drawing')) is not None)
        for r in par.findall(q('r')):
            par.remove(r)
        for k, (cx, cy) in enumerate(row):
            if k:
                sp = etree.SubElement(par, q('r')); t = etree.SubElement(sp, q('t')); t.text = '  '
                t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            r = copy.deepcopy(run); par.append(r)
            r.find('.//' + f'{{{A}}}blip').set(f'{{{R}}}embed', add_media(T, paths[i]))
            for ext in list(r.iter(f'{{{WP}}}extent')) + list(r.iter(f'{{{A}}}ext')):
                if ext.get('cx') is not None:
                    ext.set('cx', str(cx)); ext.set('cy', str(cy))
            for d in r.iter(f'{{{WP}}}docPr'):
                T.next_docpr += 1; d.set('id', str(T.next_docpr)); d.set('name', f'Picture {T.next_docpr}')
            i += 1
        pars.append(par)
    return pars


def table(T, proto_tbl, rows):
    tbl = clone(T, proto_tbl)
    n = len(rows[0])
    grid = tbl.find(q('tblGrid'))
    for g in list(grid):
        grid.remove(g)
    for _ in range(n):
        g = etree.SubElement(grid, q('gridCol')); g.set(q('w'), str(9017 // n))
    trs = tbl.findall(q('tr'))
    head, body = trs[0], trs[1]
    for tr in trs:
        tbl.remove(tr)
    for k, values in enumerate(rows):
        tr = copy.deepcopy(head if k == 0 else body)
        tcs = tr.findall(q('tc'))
        for tc in tcs[1:]:
            tr.remove(tc)
        for _ in range(n - 1):
            tr.append(copy.deepcopy(tcs[0]))
        for tc, v in zip(tr.findall(q('tc')), values):
            cell_lines(T, tc, [v])
            if k == 0 or values[0] == 'Total':
                for r in tc.iter(q('r')):
                    rpr = r.find(q('rPr'))
                    if rpr is None:
                        rpr = etree.Element(q('rPr')); r.insert(0, rpr)
                    pos = sum(1 for c in rpr if c.tag in (q('rStyle'), q('rFonts')))
                    rpr.insert(pos, etree.Element(q('bCs'))); rpr.insert(pos, etree.Element(q('b')))
        tbl.append(tr)
    return tbl


def chapter5(T):
    for n, s in ((546, ''), (547, 'REQUIREMENTS ANALYSIS'), (551, 'Introduction'), (554, 'Functional Requirements'),
                 (556, 'The functional capabilities'), (687, ''), (688, 'Figure'), (889, 'Column Name'), (890, 'Table'),
                 (980, 'This chapter presented'), (987, ''), (988, ''), (989, 'CONCLUSION')):
        T.check(n, s)
    missing = [i[1] for i in CH5 if i[0] == 'p' and i[1] not in H5 and i[1] not in ('P26', 'P27', 'P27b')]
    assert not missing, f'Chapter 5 texts missing: {missing}'
    out = [clone(T, T.p(n)) for n in (544, 545, 546)]
    title = clone(T, T.p(547)); T.set_text(title, CH5[0][1])
    r0 = title.find(q('r')); r0.replace(r0.find(q('rPr')), copy.deepcopy(T.p(547).find(q('r')).find(q('rPr'))))
    out += [title] + [clone(T, T.p(n)) for n in (548, 549, 550)]
    body = [i for i in CH5[1:]]
    fig_n = tbl_n = 0
    for k, item in enumerate(body):
        kind = item[0]
        nxt = body[k + 1][0] if k + 1 < len(body) else 'h2'
        if kind == 'h2':
            e = clone(T, T.p(551)); T.set_text(e, item[1]); out.append(e)
        elif kind == 'h3':
            e = clone(T, T.p(554)); T.set_text(e, item[1]); out.append(e)
        elif kind == 'p':
            text = H5.get(item[1], item[2])
            src = 980 if nxt in ('h2', 'h3') else 556            # last paragraph before a heading: FYP1 "Para4lines"-like spacing
            e = clone(T, T.p(556)); T.set_text(e, text)
            if src == 980:
                e.replace(e.find(q('pPr')), copy.deepcopy(T.p(543).find(q('pPr'))))
            out.append(e)
        elif kind == 'fig':
            fig_n += 1
            side = any('-app-' in f for f in item[2])
            out += picture(T, T.p(687), item[2], side)
            cap = caption_tail(clone(T, T.p(688)), item[1]); set_seq(cap, fig_n); out.append(cap)
        elif kind == 'tbl':
            tbl_n += 1
            out.append(table(T, T.p(889), item[2]))
            cap = caption_tail(clone(T, T.p(890)), item[1]); set_seq(cap, tbl_n); out.append(cap)
            out.append(clone(T, T.p(891)))
    # The FYP1 chapters start on a new page only because of empty lines; the old Chapter 5 (now 6) gets a real page break.
    brk = clone(T, T.p(987)); r = etree.SubElement(brk, q('r')); b = etree.SubElement(r, q('br')); b.set(q('type'), 'page')
    out.append(brk)
    anchor = T.p(987)
    for e in out:
        anchor.addprevious(e)
    print(f'Chapter 5: {fig_n} figures, {tbl_n} tables, {sum(1 for i in body if i[0] == "p")} paragraphs')
