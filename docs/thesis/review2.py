# Corrections from the supervisor's review (12 Dec 2026), applied after all chapters are built (called from build_thesis.py).
# FYP1 paragraph numbers (T.p(n)) are those of the FYP1 thesis file, as in the other chapter modules.
import copy
from lxml import etree
from chapter4 import q, clone

WPD = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
wp = lambda t: f'{{{WPD}}}{t}'


def anchor_to_inline(anchor):
    """A floating picture (wp:anchor) becomes an inline picture with the same size and image."""
    inline = etree.Element(wp('inline'), distT='0', distB='0', distL='0', distR='0')
    for tag in ('extent', 'effectExtent', 'docPr', 'cNvGraphicFramePr'):
        e = anchor.find(wp(tag))
        if e is not None:
            inline.append(copy.deepcopy(e))
    inline.append(copy.deepcopy(anchor.find('{http://schemas.openxmlformats.org/drawingml/2006/main}graphic')))
    anchor.getparent().replace(anchor, inline)


def picture_paragraph(T, src_par, proto_par):
    """Moves the drawing run(s) of src_par into a new centred paragraph (copy of proto_par's formatting)."""
    par = clone(T, proto_par)
    for r in par.findall(q('r')):
        par.remove(r)
    for r in [r for r in src_par.findall(q('r')) if r.find(q('drawing')) is not None]:
        src_par.remove(r); par.append(r)
    for a in list(par.iter(wp('anchor'))):
        anchor_to_inline(a)
    return par


def supervisor_fixes(T):
    for n, s in ((306, 'To elicit system requirements'), (309, 'To test and evaluate'), (434, 'The results of the survey'),
                 (508, 'In the case of the Smart'), (509, 'Figure'), (512, 'The Gantt charts'), (854, ''), (855, 'Figure')):
        T.check(n, s)
    # 1. Title page date: "JUNE" sits in a content control, " 2026" outside it
    for t in T.p(32).iter(q('t')):
        if t.text == 'JUNE':
            t.text = 'DECEMBER'
    assert T.text(T.p(32)).strip() == 'DECEMBER 2026', T.text(T.p(32))

    # 2. Project objectives restart at (i): the Problem Statement list (Chapter 1) shares their list definition
    new_id = T.new_list(21)
    for n in (306, 307, 308, 309):
        T.p(n).find('.//' + q('numId')).set(q('val'), new_id)

    # 3. Chapter titles inside the Heading 1 paragraph (as in Chapter 1), so the table of contents shows them
    body = list(T.body)
    for i, e in enumerate(body):
        if e.tag != q('p'):
            continue
        st = e.find(q('pPr') + '/' + q('pStyle'))
        if st is None or st.get(q('val')) != 'Heading1' or T.text(e).strip():
            continue
        title = next((x for x in body[i + 1:i + 4] if x.tag == q('p') and T.text(x).strip()), None)
        if title is None:
            continue
        run = copy.deepcopy(next(r for r in T.p(291).iter(q('r')) if r.find(q('t')) is not None and (r.find(q('t')).text or '').strip()))
        for t in list(run.iter(q('t')))[1:]:
            t.getparent().remove(t)
        run.find(q('t')).text = T.text(title).strip()
        e.append(run)
        T.body.remove(title)

    # 4. WBS and ERD: inline pictures above their captions instead of floating beside headings
    T.p(509).addprevious(picture_paragraph(T, T.p(508), T.p(687)))
    for a in list(T.p(854).iter(wp('anchor'))):
        anchor_to_inline(a)
    jc = T.p(854).find(q('pPr') + '/' + q('jc'))
    if jc is None:
        jc = etree.SubElement(T.p(854).find(q('pPr')), q('jc'))
    jc.set(q('val'), 'center')

    # 5. Figure references in the text (supervisor's comments)
    T.p(508).addnext(T.clone(508, 'Figure 3.1 illustrates the Work Breakdown Structure of the ELDERA project, organized according to '
                                  'Sprint 0 and the four development Sprints.'))
    T.replace(434, 'and Figures 2.8 and 2.9 show respondents\' previous use of, and satisfaction with, digital elderly care '
                   'applications.', 'Figure 2.8 shows respondents\' previous use of digital elderly care applications, and Figure 2.9 '
                                    'shows how satisfied they were with the applications they had used.')
    T.append(512, 'The PSM 1 Gantt chart and the PSM 2 Gantt chart are shown in Figure 6.1 and Figure 6.2 in Appendix A.')
    admin_accounts(T)
    declarations(T)
    # Ch3: where the evidence of the Sprint Reviews is kept (supervisor's review)
    T.append(492, 'The records of every Sprint Review, namely the step-by-step test guide with the result of each step and the change '
                  'requests that followed, were kept in the project repository. Every use case of SRS Version 2.0 carries its user '
                  'story and acceptance criteria and is traced to its test cases in the STD (Appendix A of the STD).')
    chapter_titles(T)
    print('Supervisor fixes: done')


def chapter_titles(T):
    # Chapters 2-6: the title is centred under "CHAPTER n" like Chapter 1 (the FYP1 file had them left-aligned)
    for par in list(T.body.iter(q('p'))):
        ppr = par.find(q('pPr'))
        st = ppr.find(q('pStyle')) if ppr is not None else None
        if st is None or st.get(q('val')) != 'Heading1':
            continue
        jc = ppr.find(q('jc'))
        if jc is not None:
            ppr.remove(jc)
        if ppr.find(q('ind')) is None:
            ind = etree.SubElement(ppr, q('ind')); ind.set(q('left'), '0')
            # keep the schema order: ind comes before jc/rPr
            r = ppr.find(q('rPr'))
            if r is not None:
                r.addprevious(ind)
        # title on its own line under "CHAPTER n" (Chapter 1 has three line breaks before its title)
        first = next((r for r in par.iter(q('r')) if r.find(q('t')) is not None or r.find(q('br')) is not None), None)
        if first is not None and first.find(q('br')) is None:
            t = first.find(q('t'))
            for _ in range(3):
                t.addprevious(etree.Element(q('br')))
        # every chapter starts at the top of a new page; empty paragraphs left before it in the FYP1 file are removed
        prev = par.getprevious()
        while prev is not None and prev.tag == q('p') and not ''.join(prev.itertext()).strip() \
                and next(prev.iter(q('sectPr'), q('drawing'), q('pict'), q('object'), q('fldChar'), q('bookmarkStart')), None) is None:
            nxt = prev.getprevious(); prev.getparent().remove(prev); prev = nxt
        if ppr.find(q('pageBreakBefore')) is None:
            pb = etree.Element(q('pageBreakBefore')); st.addnext(pb)
        if ppr.find(q('tabs')) is None:
            tabs = etree.Element(q('tabs')); tab = etree.SubElement(tabs, q('tab'))
            tab.set(q('val'), 'clear'); tab.set(q('pos'), '3417'); ppr.find(q('pageBreakBefore')).addnext(tabs)


def admin_accounts(T):
    """Supervisor's review: state clearly how administrator accounts are created (same sentence as SRS and SDD)."""
    T.check(573, 'Twenty')
    T.replace(556, 'All user types \u2014 elderly users, caregivers, family members and administrators \u2014 shall have the ability to register and log onto the application',
              'Elderly users, caregivers and family members shall have the ability to register, and all user types \u2014 including '
              'administrators, whose accounts are created by the system developer directly in the database \u2014 shall be able to log onto the application')
    T.replace(573, 'All actors needed to register and log into the system prior to being able to utilize any of the system\'s functionality.',
              'Elderly users, caregivers and family members needed to register and log into the system prior to being able to utilize any of '
              'the system\'s functionality, whereas administrator accounts are created by the system developer directly in the database, '
              'so administrators only log in.')


DATE = '12 DECEMBER 2026'


def declarations(T):
    """Student's matric number (QIU231SECJ005, as on the PSZ form) and the PSM 2 dates on the declaration pages."""
    T.check(2418, 'Prepared by:')
    T.replace(2418, 'QIU230005', 'QIU231SECJ005')
    for t in T.p(10).iter(q('t')):                        # PSZ 19:16 form (the text boxes appear twice in the file)
        if t.text == 'Date:  13 JUNE 2026':
            t.text = f'Date:  {DATE}'
        if t.text == ' 2025/2026 - 2':                     # PSM 2 is in the first semester of 2026/2027
            t.text = ' 2026/2027 - 1'
        elif t.text == 'Date:   ':
            t.text = f'Date:  {DATE}'
    ts = list(T.p(18).iter(q('t')))                        # supervisor's declaration: "Date : ____"
    i = next(k for k, t in enumerate(ts) if t.text == 'Date')
    ts[i + 2].text = f' {DATE.title()}'
    T.replace(44, '6 June 2026', DATE.title())            # student's declaration
