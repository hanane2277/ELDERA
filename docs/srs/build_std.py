# Builds STD Version 2.0 (FYP2 STD template) for the Smart Elder Care Mobile Application.
# Test case numbers follow the use case numbers of SRS Version 2.0 (TC001 tests UC001). Expected results come from the
# use case flows; actual results are the real results of the automated tests (backend/tests), the black-box script
# (docs/testing/EP_BVA_RESULTS.md) and the user acceptance test (docs/testing/UAT_RESULTS.md).
#   python build_std.py <output.docx>
import glob, os, re, sys
from fyp1 import para as P1
from srs_doc import SrsDoc
from srs_usecases import USE_CASES as UC, MODULES as SRS_MODULES
from sdd_model import MODULES as SDD_MODULES
from std_cases import CASES

HERE = os.path.dirname(os.path.abspath(__file__))
TESTING = os.path.join(HERE, '..', 'testing')
NAME = 'Smart Elder Care Mobile Application'
AUTHOR = 'Hanane Mohsen Molla Mirzaie'
d = SrsDoc(os.path.join(HERE, 'STD-template.docx'))

# ---------------------------------------------------------------- data
SRC = {os.path.basename(f): open(f, encoding='utf-8').read().replace('\\', '')
       for f in glob.glob(os.path.join(HERE, '..', '..', 'backend', 'tests', '**', '*.test.js'), recursive=True)}


def full_title(ev):
    """Quote the complete name of the automated test (some names still start with a Version 1.0 test number)."""
    m = re.match(r'Automated test (\S+) — "(.+)" passed(.*)', ev)
    if not m:
        return ev
    src = SRC[m.group(1)]
    i = src.find(m.group(2))
    assert i >= 0, ev
    start = max(src.rfind("'", 0, i), src.rfind('"', 0, i), src.rfind('`', 0, i)) + 1
    end = min(x for x in (src.find("'", i), src.find('"', i)) if x > 0)
    return f'Automated test {m.group(1)} — "{src[start:end]}" passed{m.group(3)}'


BB_UC = {'CR-35': 'UC025', 'CR-41': 'UC027', 'CR-39': 'UC026'}
BB = {}
for line in open(os.path.join(TESTING, 'EP_BVA_RESULTS.md'), encoding='utf-8'):
    if line.startswith('| BB-'):
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        uc = c[1].split()[0]
        BB.setdefault(BB_UC.get(uc, uc), []).append(c)          # id, use case, technique, input, expected, actual, result

SDMAP, n = {}, 0
for code, m in SDD_MODULES.items():
    for u in m['ucs']:
        n += 1; SDMAP[u] = (f'SD{n:03d}', code)


def steps_from_flow(uc):
    """Normal flow -> (step, expected result) pairs: the actor's steps, each with the system's answers that follow it."""
    pairs, step = [], None
    for s in uc['nf']:
        system = s.startswith(('The system', 'System', "The elderly user's phone", 'The application'))
        if system and pairs and step is None:
            pairs[-1] = (pairs[-1][0], pairs[-1][1] + ' ' + s)
        elif system:
            pairs.append((step, s)); step = None
        else:
            if step is not None:
                pairs.append((step, '-'))
            step = s
    if step is not None:
        pairs.append((step, '-'))
    return pairs


# ---------------------------------------------------------------- cover and revision page
d.replace('Project Title', f'{NAME} (ELDERA)')
d.replace('Version 1.0', 'Version 2.0')
d.replace('Printing Date', '27 November 2026')
d.replace('Department and Faculty', 'School of Computing, Faculty of Engineering, Universiti Teknologi Malaysia')
d.replace('Prepared by:', f'Prepared by: {AUTHOR}', startswith=True)
d.replace('Describe the content of the current version.', [
    'This document is Version 2.0 of the Software Test Documentation (STD) for the Smart Elder Care Mobile Application (ELDERA). '
    'It updates Version 1.0 (PSM 1), which planned the tests, with the tests that were carried out in PSM 2: two test cases for each '
    'of the 28 use cases of SRS Version 2.0 with their actual results, the black-box test cases designed with equivalence '
    'partitioning and boundary value analysis, the test approach analysis, the traceability matrix and the results of the user '
    'acceptance test. Test case numbers now follow the use case numbers (TC001 tests UC001).'])
d.replace('State the targeted audience.', ['This STD is intended for the following audiences:',
                                           '•  Project Supervisor: Mr. Sasan Sarbast, for review and evaluation of the testing',
                                           '•  Evaluation Panel: UTM FYP evaluation committee, for assessment of the test documentation',
                                           f'•  Developer: {AUTHOR}, as the record of the testing carried out in PSM 2'])
d.replace('List the team members and respective assigned module.', [f'{AUTHOR} — Developer / Tester: all modules (UC001 to UC028).'])
d.fill_table('Version', [['1.0', AUTHOR, 'Initial Submission: planned test cases', '06/06/2026'],
                         ['2.0', AUTHOR, 'PSM 2: test cases for UC001 to UC028 with actual results, EP/BVA, UAT', '27/11/2026']],
             widths=[1.8, 3.4, 7.6, 2.6])
# the template's own note about itself is removed
for para in list(d.d.paragraphs):
    if para.text.strip() == 'Note:' or para.text.strip().startswith('This template is an annotated outline'):
        para._p.getparent().remove(para._p)
d.toc()

# ---------------------------------------------------------------- 1. Introduction
d.h1('Introduction', newpage=False)
d.h(2, '1.1 Purpose')
d.p('This Software Test Documentation (STD) provides the information about the testing activities carried out for the Smart Elder '
    'Care Mobile Application during PSM 2. It contains the test cases with their test data, expected results, actual results and '
    'pass or fail status, the design of the test cases with equivalence partitioning and boundary value analysis, and the results '
    'of the user acceptance test.')
d.p(f'This STD is intended for the project supervisor Mr. Sasan Sarbast, the UTM FYP evaluation panel, and the developer {AUTHOR}.')
d.h(2, '1.2 Scope')
d.p('The software product is the Smart Elder Care Mobile Application (ELDERA), a native Android application with a Node.js and '
    'Express.js back end and a MySQL database, which connects elderly users, caregivers, family members and administrators. It '
    'provides registration and login with password reset, service and companionship requests with a rule-based AI caregiver '
    'recommendation, emergency SOS alerts with a text message when there is no internet, medication management and reminders, chat '
    'and notifications, a family monitoring dashboard, a daily mood check-in, health readings and a rule-based AI wellbeing insight.')
d.p('The testing covers all 28 use cases of SRS Version 2.0 at three levels: automated unit and integration tests of the back end '
    '(261 tests) and of the Android application (86 tests), black-box tests of the input rules (88 test cases), and user acceptance '
    'testing with 21 representative users. All automated tests were run against a separate test database.')
d.h(2, '1.3 Definitions, Acronyms and Abbreviations')
d.table_caption('Definitions, Acronyms and Abbreviations')
d.table([['Term', 'Definition'],
         ['STD', 'Software Test Documentation'], ['SRS', 'Software Requirements Specification'], ['SDD / SDS', 'Software Design Description / Specification'],
         ['UC', 'Use case'], ['TC', 'Test case'], ['SD', 'Sequence diagram'], ['EP', 'Equivalence Partitioning: inputs that the system should treat in the same way form one class, and one value of each class is tested'],
         ['BVA', 'Boundary Value Analysis: the values on each limit and just outside it are tested'], ['UAT', 'User Acceptance Testing'],
         ['SUS', 'System Usability Scale, a ten-question usability questionnaire scored from 0 to 100'], ['API', 'Application Programming Interface'],
         ['JWT', 'JSON Web Token'], ['RBAC', 'Role-Based Access Control'], ['Jest / Supertest', 'JavaScript test framework / library for HTTP tests'],
         ['APK', 'Android application package (installable file)']], [3.6, 12.4])
d.h(2, '1.4 References')
d.table_caption('References')
d.table([['No.', 'Reference'],
         ['1', f'{AUTHOR} (2026). Software Requirements Specification (SRS), Smart Elder Care Mobile Application, Version 2.0. Universiti Teknologi Malaysia.'],
         ['2', f'{AUTHOR} (2026). Software Design Specification (SDS), Smart Elder Care Mobile Application, Version 2.0. Universiti Teknologi Malaysia.'],
         ['3', 'IEEE (2008). IEEE Std 829-2008, IEEE Standard for Software and System Test Documentation. IEEE.'],
         ['4', 'Pressman, R. S., & Maxim, B. R. (2020). Software engineering: A practitioner\'s approach (9th ed.). McGraw-Hill Education.'],
         ['5', 'Brooke, J. (1996). SUS: A "quick and dirty" usability scale. In P. W. Jordan et al. (Eds.), Usability Evaluation in Industry (pp. 189-194). Taylor & Francis.']],
        [1.4, 14.6])
d.h(2, '1.5 System Overview')
d.p('The Smart Elder Care Mobile Application is a three-tier client-server system: the Android application (Kotlin, Jetpack '
    'Compose), the back end (Node.js, Express.js, Socket.IO, Firebase Cloud Messaging) and the MySQL database, deployed on the '
    'Railway cloud platform. Its twelve modules and 28 use cases are described in SRS Version 2.0.')
d.p('This STD is organised in four sections. Section 1 introduces the document. Section 2 gives the test cases of every use case, '
    'grouped by module: two functional test cases per use case and, where the use case has input rules, its black-box test cases. '
    'Section 3 explains how the test cases were designed with equivalence partitioning and boundary value analysis and discusses '
    'the results. Section 4 contains the traceability matrix (Appendix A) and the user acceptance test results (Appendix B).')

# ---------------------------------------------------------------- 2. Test cases
d.h1('Test Cases, Data and Expected Results')
d.p('Each use case is tested by the test cases TCnnn_01, which follows its normal flow, and TCnnn_02, which tests an alternative or '
    'exception flow. The actual result names its evidence: an automated test that was run against the real server and test database '
    '(all 261 back-end tests passed on 22 November 2026), or a check of the application on the Android emulator with release 1.0.4. '
    'Some automated test names still begin with the test numbers of Version 1.0, in which the test cases were numbered one lower than '
    'the use cases. The black-box test cases (BB-nn) were run by a script against the real server; all 88 passed.')
total_tc = 0
for mi, (mod, purpose, ucs) in enumerate(SRS_MODULES, 1):
    for u in ucs:
        uc, c = UC[u], CASES[u]
        tc = 'TC' + u[2:]
        d.h(2, f'Test {tc} for Module <{mod}>: <{uc["name"]} ({u})>')
        bb = BB.get(u, [])
        d.p('This test contains the following test cases:')
        d.bullets([f'{tc}_01: {c["t1"]}', f'{tc}_02: {c["t2"]}'] + ([f'{tc}_03: black-box test cases {bb[0][0]} to {bb[-1][0]}'] if bb else []))
        for k, (title, data, steps, ev) in enumerate([(c['t1'], c['d1'], steps_from_flow(uc), c['e1']),
                                                      (c['t2'], c['d2'], c['s2'], c['e2'])], 1):
            total_tc += 1
            d.table_caption(f'{tc}_0{k}: {title}')
            d.table([['Test Case ID', f'{tc}_0{k}'],
                     ['Test Case Description', title],
                     ['Prerequisites', uc['pre']],
                     ['Test Data', data],
                     ['Test Steps and Expected Results', [f'{i}. {s} → {e}' for i, (s, e) in enumerate(steps, 1)]],
                     ['Acceptance Criteria Tested', f'{u}-AC0{k}: {uc["ac"][k - 1]}'],
                     ['Actual Result', ['As expected.'] + [full_title(e) for e in ev]],
                     ['Pass / Fail', 'Pass']], [4.2, 11.8], header=False, size=10, first_col_bold=True)
        if bb:
            d.p(f'The black-box test cases of {tc}_03 check the input rules named in the acceptance criteria of {u} '
                f'(SRS Version 2.0, Section 3.2).')
            d.table_caption(f'{tc}_03: Black-box test cases of {u} (EP and BVA)')
            d.table([['Test Case ID', 'Input data', 'Expected result', 'Actual result', 'Pass / Fail']] +
                    [[r[0], f'{r[2]}: {r[3]}', r[4], r[5], r[6]] for r in bb], [2.0, 7.2, 2.4, 2.4, 2.0], size=9)

# ---------------------------------------------------------------- 2.x Non-functional requirement tests (supervisor's review)
def _md_rows(name):
    path = os.path.join(TESTING, name)
    if not os.path.exists(path):
        return None, []
    text = open(path, encoding='utf-8').read()
    rows = [[c.strip().replace('<br>', '; ') for c in l.strip().strip('|').split('|')] for l in text.splitlines()
            if l.startswith('| ') and not l.startswith('| ID') and not l.startswith('| Used for')]
    return text, rows


nfr_text, nfr = _md_rows('NFR_RESULTS.md')
con_text, con = _md_rows('CONTRAST_RESULTS.md')
av_path = os.path.join(TESTING, 'AVAILABILITY_RESULTS.md')
av_text = open(av_path, encoding='utf-8').read() if os.path.exists(av_path) else ''
d.h(2, 'Test of the Non-Functional Requirements')
d.p('The non-functional requirements of SRS Version 2.0 (Sections 3.3 to 3.6) were tested by measurement. Response time, SOS '
    'delivery time, concurrent use and access control were measured by a script (backend/tests/nfr/nfr.js) that runs the real '
    'back end with Socket.IO and MySQL on the development laptop; colour contrast was computed from the theme file of the '
    'application; and availability was measured by calling the online server at a fixed interval. The test environment and '
    'the method of each test are given in the table.')
rows = [['Test ID', 'Requirement', 'Measurement method and measured result', 'Pass / Fail']]
by_id = {r[0]: r for r in nfr}
for tid in ('NFR-TC01', 'NFR-TC02', 'NFR-TC03'):
    if tid in by_id:
        r = by_id[tid]; rows.append([tid, r[1], r[2] + '. ' + r[3], r[4]])
if con:
    passed = sum(1 for r in con if r[-1] == 'Pass')
    fails = [f"{r[0]} ({r[3]}, required {r[4]})" for r in con if r[-1] == 'Fail']
    rows.append(['NFR-TC04', 'Text colours meet the WCAG 2.1 AA contrast ratio',
                 f'Contrast of {len(con)} text and background colour pairs computed from the theme file: {passed} meet WCAG 2.1 AA'
                 + (f'; not met: {"; ".join(fails)}' if fails else ''), 'Pass' if not fails else 'Fail (partly)'])
if av_text:
    line = next((l for l in av_text.splitlines() if l.startswith('**Result')), '').replace('**', '')
    meth = next((l for l in av_text.splitlines() if l.startswith('Measured by')), '')
    pct = float(line.split('availability ')[1].split(' %')[0]) if 'availability ' in line else 0
    rows.append(['NFR-TC05', 'Availability of at least 95 %', f'{meth.replace("`", "")} {line} Only this period was observed.',
                 'Pass (for the observed period)' if pct >= 95 else 'Fail'])
rows.append(['NFR-TC06', 'Works on Android 8.0 (API 26) and later',
             'The application is built with minimum API 26 and target API 37. It was run on the Android 17 (API 37) emulator for all '
             'functional tests and on the Android phones used in the user acceptance test. '
             'Devices with each Android version from 8.0 to 16 were not tested individually.', 'Partly verified'])
if 'NFR-TC07' in by_id:
    r = by_id['NFR-TC07']; rows.append(['NFR-TC07', r[1], r[2] + '. ' + r[3], r[4]])
d.table_caption('Non-Functional Requirement Tests')
d.table(rows, [2.2, 3.8, 8.0, 2.0], size=9)
if not nfr:
    d.p('NFR-TC01 to NFR-TC03 and NFR-TC07 could not be run because the test database was not available when this version was built.', italic=True)

# ---------------------------------------------------------------- 3. Test approach analysis
d.h1('Test Approach Analysis')
d.p('The test cases were designed in three levels. First, automated unit and integration tests were written together with the code '
    'in every Sprint and run after every change: Jest and Supertest send real HTTP requests to the back end, which uses a separate '
    'test database, and JUnit tests check the Android ViewModels and repositories with a mock web server. Second, the functional test '
    'cases of Section 2 were derived from the normal, alternative and exception flows of each use case in SRS Version 2.0. Third, '
    'black-box test cases were designed for every use case that accepts user input, with equivalence partitioning (EP) and boundary '
    'value analysis (BVA), as explained below. The usability of the system was then evaluated with users (Appendix B).')
d.p('For every input field, the valid values form one valid EP class, and each way in which a value can be wrong forms an invalid '
    'class (for example a password without a digit). One representative of each class was tested. For every limit of a numeric or '
    'length rule, BVA tests the value just below the limit, on the limit and, where relevant, just above it. The rules come from the '
    'validation of the back end, which the Android application repeats before sending a request.')
for u in sorted(BB):
    d.h(2, f'{u}: {UC[u]["name"]}')
    groups = {}
    for r in BB[u]:
        groups.setdefault(r[2].split(' (')[0], []).append(r)
    items = []
    for r in BB[u]:
        items.append(f'{r[0]} {r[2]}: {r[3]} → expected {r[4]}')
    d.bullets(items)
d.h(2, 'Discussion')
d.p('All 261 back-end tests, all 86 Android tests, all 56 functional test cases and all 88 black-box test cases passed. The '
    'approach was successful because the tests were written in the same Sprint as the code and were run again after every change, '
    'so a change that broke an earlier feature was found at once. Several defects were found and fixed this way during the Sprints, '
    'for example a medicine dose time with milliseconds that was not found again, and inputs that the PSM 1 design had left '
    'undefined, such as the request time window and the reading limits, were turned into explicit rules with boundary tests. The '
    'limits of the approach are that the Android screens were checked by hand on the emulator rather than by automated interface '
    'tests, and that the push notifications and text messages depend on external services that were tested on the emulator only. '
    'One case is a known limitation rather than a passed test: when there is neither internet access nor mobile network service, '
    'no alert can leave the phone. The application then hands the text message to the phone\'s messaging service and shows "Text '
    'message sent" without confirming delivery; this is recorded as a limitation in Chapter 6 of the thesis and as future work.')

# ---------------------------------------------------------------- 4. Additional material
d.h1('Additional Material')
d.h(2, 'Appendix A: Traceability Matrix')
d.table_caption('Traceability Matrix')
d.table([['Test Case ID', 'Use Case ID / Sequence Diagram ID', 'Package ID']] +
        [[f'TC{u[2:]} for {SDD_MODULES[SDMAP[u][1]]["name"]} (TC{u[2:]}_01, TC{u[2:]}_02' + (f', TC{u[2:]}_03' if u in BB else '') + ')',
          f'{u} / {SDMAP[u][0]}', SDMAP[u][1]] for u in sorted(UC)], [8.0, 4.6, 3.4], size=10)
d.h(2, 'Appendix B: User Acceptance Test Results')
d.p('The user acceptance test was carried out on 26 and 27 November 2026 with 21 participants: 7 elderly users, 8 family members and '
    '6 caregivers. The release version 1.0.4 was installed on an Android phone for each participant, who created an account and '
    'carried out the tasks of their role without help. Each task was marked as done without help (S), done with a hint (H) or not '
    'done (F), and the participants then answered the ten System Usability Scale (SUS) questions and four ELDERA questions. The '
    'acceptance criteria were at least 80 % of tasks done without help and a mean SUS score of at least 68.')
uat = open(os.path.join(TESTING, 'UAT_RESULTS.md'), encoding='utf-8').read()


def md_table(after):
    seg = uat.split(after, 1)[1]
    rows = []
    for line in seg.splitlines():
        if line.startswith('|'):
            if set(line.replace('|', '').strip()) <= set('-'):
                continue
            rows.append([x.strip().replace('**', '') for x in line.strip().strip('|').split('|')])
        elif rows:
            break
    return rows


groups = md_table('## Task results')
d.table_caption('Task Results and SUS by User Group')
d.table(groups, [3.4, 2.2, 1.6, 3.0, 2.2, 1.8, 1.8], size=10)
d.table_caption('Results of Each Task')
tasks = md_table('| Task | S | H | F |\n')
d.table([['Task', 'S', 'H', 'F']] + tasks if tasks and tasks[0][0] != 'Task' else tasks, [4, 4, 4, 4], size=10)
d.table_caption('SUS Score of Each Participant')
d.table(md_table('## System Usability Scale'), [2.6, 4.0, 3.2, 3.2, 3.0], size=10)
d.table_caption('Answers to the ELDERA Questions')
d.table(md_table('## ELDERA questions'), [12.0, 4.0], size=10)
crit = uat.split('## Acceptance criteria', 1)[1].strip().splitlines()
d.p('Acceptance criteria:', bold=True)
d.bullets([l.lstrip('- ').replace('**', '') for l in crit if l.startswith('-')])
d.p('Of the 150 tasks, 125 (83.3 %) were done without help and none were left undone, and the mean SUS score was 82.1 (median 90). '
    'One participant gave a SUS score of 0 by choosing the most negative answer to every question, although the same participant '
    'did every task without help and gave the highest mark to all ELDERA questions; this response was kept, and the median is '
    'reported as well. Both acceptance criteria were met.')

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'STD_v2.0.docx')
d.save(out)
print('saved', out, '| functional test cases:', total_tc, '| black-box:', sum(len(v) for v in BB.values()))
