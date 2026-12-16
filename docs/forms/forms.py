# Fills Section A (student and project info) of the PSM 2 forms from templates_FYP2, and the Response to Comment form.
# Fields signed or decided by the supervisor, the examiners or Turnitin stay empty.
#   python forms.py <templates_dir> <out_dir> <student_email>
import copy, os, re, shutil, sys, zipfile
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: f'{{{W}}}{t}'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thesis'))
from checklist import ROWS  # the supervisor's comments and what was done for each

SESSION = '2026/2027 - 1'
INFO = {
    'Name:': 'Hanane Mohsen Molla Mirzaie',
    'Project Title:': 'ELDERA (Smart Elderly Care System Using AI)',
    'Supervisor:': 'Mr. Sasan Sarbast',
    'Project Type:': 'System Development',
    'Matric. No.:': 'QIU231SECJ005',
    'Year/Course:': 'Bachelor of Computer Science (Software Engineering)',
}


def ptext(p):
    return ''.join(t.text or '' for t in p.iter(q('t')))


def norm(s):
    return re.sub(r'\s+', '', s)


def add_run(p, text, bold=False):
    r = etree.SubElement(p, q('r'))
    rpr = etree.SubElement(r, q('rPr'))
    if bold:
        etree.SubElement(rpr, q('b'))
    sz = etree.SubElement(rpr, q('sz')); sz.set(q('val'), '20')
    t = etree.SubElement(r, q('t')); t.text = ' ' + text; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')


def fill_labels(root, info):
    # a label paragraph ("Name:", "Matric . No.:" ...) gets its value appended; text boxes have a VML copy, both are filled
    done = set()
    for p in root.iter(q('p')):
        n = norm(ptext(p))
        for label, value in info.items():
            if value and n.startswith(norm(label)) and len(n) <= len(norm(label)) + 2:
                add_run(p, value); done.add(label)
    return done


def session(root):
    for p in root.iter(q('p')):
        if norm(ptext(p)).startswith('Session/Semester:'):
            ts = list(p.iter(q('t')))
            for t in ts:
                t.text = (t.text or '').replace('…', '').replace('.', '') if '…' in (t.text or '') else t.text
            add_run(p, SESSION)


def open_doc(path):
    z = zipfile.ZipFile(path)
    return z, etree.fromstring(z.read('word/document.xml'))


def save_doc(src, root, out):
    tmp = out + '.tmp'
    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            data = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True) if it.filename == 'word/document.xml' else zi.read(it.filename)
            zo.writestr(it, data)
    os.replace(tmp, out)


def set_cell(tc, text, bold=False):
    ps = tc.findall(q('p'))
    for p in ps[1:]:
        tc.remove(p)
    p = ps[0]
    for r in p.findall(q('r')):
        p.remove(r)
    for k, line in enumerate(text.split('\n')):
        if k:
            br = etree.SubElement(etree.SubElement(p, q('r')), q('br'))
        add_run(p, line, bold)
        p[-1].find(q('t')).text = line


def response_form(src, out, info):
    z, root = open_doc(src)
    session(root)
    for p in root.iter(q('p')):  # the template says PSM 1
        ts = list(p.iter(q('t')))
        for a, b in zip(ts, ts[1:]):
            if (a.text or '').strip() == 'PSM' and (b.text or '').strip() == '1':
                b.text = b.text.replace('1', '2')
        if ts and norm(ptext(p)).startswith('PSM2(SEC_4134') and not ptext(p).rstrip().endswith(')'):
            ts[-1].text = ts[-1].text + ')'
    # Section A table: "Label:" cells get their values
    labels = {**info, 'E-mail Add.:': info['E-mail Add.:']}
    for tc in root.iter(q('tc')):
        n = norm(ptext(tc))
        for label, value in labels.items():
            if value and n == norm(label):
                add_run(tc.find(q('p')), value)
    # Section B: one row per comment
    tbl = [t for t in root.iter(q('tbl')) if norm(ptext(t)).startswith('#CommentfromEvaluators')][0]
    rows = tbl.findall(q('tr')); proto = rows[1]
    for r in rows[1:]:
        tbl.remove(r)
    items = [(src_, c, what) for src_, c, st, what in ROWS if not st.startswith('👤')]
    for k, (who, comment, what) in enumerate(items, 1):
        tr = copy.deepcopy(proto); tcs = tr.findall(q('tc'))
        set_cell(tcs[0], str(k)); set_cell(tcs[1], f'{comment} ({who})'); set_cell(tcs[2], what)
        tbl.append(tr)
    save_doc(src, root, out)
    return len(items)


def simple_form(src, out, info):
    z, root = open_doc(src)
    session(root)
    done = fill_labels(root, info)
    save_doc(src, root, out)
    return sorted(done)


def checklist_form(src, out):
    z, root = open_doc(src)
    session(root)
    # tick every document that is ready: the cells after the item names get "✓ Done" with the file name
    ready = {'Thesis document': 'ELDERA_FYP2_Full_Report.docx / .pdf',
             'Abstract': 'in the thesis document (ABSTRACT and ABSTRAK pages)',
             'Short Paper': 'ELDERA_Short_Paper.docx / .pdf',
             'Manual': 'ELDERA_User_Manual.pdf and README.txt',
             'Code Booklet': 'ELDERA_Code_Booklet.pdf; source code ELDERA_source_code.zip (to SV)'}
    for tr in root.iter(q('tr')):
        tcs = tr.findall(q('tc'))
        if len(tcs) == 2 and ptext(tcs[0]).strip() in ('1', '2', '3', '4', '5'):
            for key, files in ready.items():
                if norm(key) in norm(ptext(tcs[1])):
                    add_run(tcs[1].findall(q('p'))[-1], f'   ✓ {files}', bold=True)
    save_doc(src, root, out)


if __name__ == '__main__':
    tdir, out, email = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    info = {**INFO, 'E-mail Add.:': email, 'No. Tel/HP:': '', 'No. NRIC/Passport:': ''}
    print('response rows', response_form(os.path.join(tdir, 'RESPONSE TO COMMENT FORM.docx'), os.path.join(out, 'Response_to_Comment_Form.docx'), info))
    for name, o in [('NO PLAGIARISM ENDORSEMENT FORM.docx', 'No_Plagiarism_Endorsement_Form.docx'),
                    ('REPORT REVIEW AND APPROVAL FORM.docx', 'Report_Review_and_Approval_Form.docx'),
                    ('REPORT CORRECTION AND RESUBMISSION FORM.docx', 'Report_Correction_and_Resubmission_Form.docx')]:
        print(o, simple_form(os.path.join(tdir, name), os.path.join(out, o), info))
    checklist_form(os.path.join(tdir, 'ONLINE THESIS SUBMISSION CHECKLIST (CODE BOOKLET TEMPLATE).docx'), os.path.join(out, 'Online_Thesis_Submission_Checklist.docx'))
    print('checklist done')
