# Checklist of the supervisor's comments (file "Hanane-comments-me (2).docx", 12 Dec 2026) with what was done for each.
#   python checklist.py <output.docx>
import sys
from docx import Document
from docx.shared import Pt, RGBColor

D, R, S = '✅ Done', '✅ Correct in the PDF', '👤 Student'
ROWS = [
    ('Supervisor', 'Tick Restricted together with Open Access (optional)', S, 'Your choice on the PSZ 19:16 form; Open Access is ticked now'),
    ('Supervisor', 'Project objectives start from (vi)', D, 'Objectives are numbered (i) to (iv) (Section 1.5)'),
    ('Supervisor', 'Abstract opening is long and emotional (optional)', D, 'Opening sentence shortened in the Abstract and the Abstrak'),
    ('Supervisor', 'WBS is discussed but its figure number is not referenced', D, 'Added: "Figure 3.1 illustrates the Work Breakdown Structure of the ELDERA project ..."'),
    ('Supervisor', 'Some tables are not referenced by number in the text', R, 'Checked by a script: every figure and table caption is referenced in the text'),
    ('Supervisor', 'Gantt charts are mentioned but not referenced by number', D, 'Section 3.4.2 refers to Figure 6.1 and Figure 6.2 in Appendix A'),
    ('Supervisor', 'Figures 2.8/2.9 and 5.2/5.3 are referenced together', D, 'Each figure is now described in its own clause'),
    ('Supervisor', 'Use case diagram (Figure 4.1) is crowded with crossing lines', D, 'Rate Caregiver moved to the shared column; the remaining crossings come from use cases shared by several actors'),
    ('Supervisor', 'Use case names may differ between diagram and descriptions', D, 'Names in all tables, captions and diagrams are those of the use case diagram and SRS (e.g. Trigger SOS, Approve Caregivers)'),
    ('Supervisor', 'Only undirected association lines between actors and use cases', D, 'All 47 actor-use case lines have no arrowheads (thesis, SRS, SDD)'),
    ('Committee', 'Number each step of the main flow on its own line', D, 'All 28 use case tables in the thesis and SRS: one numbered step per line'),
    ('Supervisor', 'SRS, SDD and STD in separate files or in the thesis?', D, 'Inside one file: ELDERA_FYP2_Full_Report (Appendices B, C, D)'),
    ('AI 1', 'Inconsistent matric number', D, 'QIU231SECJ005 everywhere (Appendix E corrected)'),
    ('AI 2', 'SRS and SDD are not included', D, 'SRS v2.0 = Appendix B, SDD v2.0 = Appendix C of the full report'),
    ('AI 3', 'Full testing documentation is missing', D, 'STD v2.0 = Appendix D of the full report'),
    ('AI 4', 'Administrator registration inconsistency', D, 'Same statement in thesis 4.2/4.3.1, SRS 2.2 and SDD 2.3: administrator accounts are created by the developer in the database; administrators only log in'),
    ('AI 5', 'Objectives mention effectiveness, evaluation measures usability', D, 'Chapter 6, Objective #4: what was measured and that the long-term effect on care is future work'),
    ('AI 6', 'Justify the AI weights and thresholds', D, 'Chapter 5: why proximity, rating and experience are weighted as they are, and that they were not learned from data'),
    ('AI 7', 'Wellbeing scoring is not a clinical diagnosis', D, 'Chapter 5 and Chapter 6 state it is an early warning for the family, not validated clinically'),
    ('AI 8', 'User story and use case traceability', D, 'Every SRS use case has its user story and acceptance criteria; each STD test case names the criterion it tests'),
    ('AI 9', 'Evidence of Scrum reviews and retrospectives', D, 'Chapter 3: the Sprint Review records (test guides with results, change requests) and their traceability'),
    ('AI 10', 'Inconsistent figure numbering and page references', D, 'All fields, table of contents and lists updated in Word before the PDF was made'),
    ('AI 11-12', 'Response form: PSM 1/PSM 2 inconsistencies, examiner names and dates', S, 'The Response to Comment form is your file to complete'),
    ('Format', 'Title page shows JUNEDECEMBER 2026', D, 'DECEMBER 2026'),
    ('Format', 'CONFIDENTIAL on two lines; information outside the border', R, 'Both are correct in the PDF made by Word (viewer problem)'),
    ('Format', 'Supervisor approval date empty', D, '12 December 2026 on the PSZ form and the supervisor declaration'),
    ('Format', 'Table of contents: chapters 2-6 without titles', D, 'CHAPTER 2 LITERATURE REVIEW ... CHAPTER 6 CONCLUSION'),
    ('Format', 'Section 3.4.2 heading wraps beside the WBS figure', D, 'WBS picture placed inline above its caption'),
    ('Format', 'Section 4.4.2 heading broken beside the ERD', D, 'ERD placed inline above its caption'),
    ('Format', 'Caption numbers such as "Figure .14"', R, 'Viewer problem; the PDF shows Figure 3.1, Table 4.1, etc.'),
    ('Format', 'Table of contents page numbers', D, 'Updated after the final formatting; checked against the PDF'),
    ('Format', 'Empty List of Symbols page', R, 'Kept because it is a page of the UTM thesis template'),
    ('Use cases', 'Acceptance criteria are only pre- and post-conditions', D, 'Verifiable criteria AC01, AC02 ... for all 28 use cases in the SRS'),
    ('Use cases', 'UC013 story mentions being charged (no payment exists)', D, 'Story rewritten: withdraw a request that has not started'),
    ('Use cases', 'UC019 in the thesis differs from the SRS', D, 'Actor Administrator, 7 steps on separate lines, as in the SRS'),
    ('Sequence diagrams', 'Use alt/opt fragments instead of separators (AI suggestion)', '➖ Not needed', 'Optional suggestion; the supervisor found the sequence diagrams fine'),
    ('Sequence diagrams', 'Thesis and SDD use different SD numbers', D, 'Cross-reference table added in Chapter 4 (Table 4.29)'),
    ('Database', 'PSM 1 data dictionary tables still in Chapter 4 (optional)', '➖ Kept', 'Optional per supervisor; Chapter 4 states they are the PSM 1 design and lists the 16 implemented tables'),
    ('Testing', 'Non-functional requirements not tested', D, 'Measured: response time, SOS delivery, 50 concurrent users, contrast, availability, compatibility, access control (STD and Chapter 5)'),
    ('Testing', 'Offline SOS test conditions inaccurate (airplane mode)', D, 'Wi-Fi disabled, mobile data disabled, cellular service available, valid contact'),
    ('Testing', 'No internet and no SMS service at all', D, 'Written as a limitation (Chapter 6 and STD): no alert can leave the phone and delivery is not yet confirmed'),
    ('UAT', 'P16 is younger than 60 but in the elderly group', D, 'Explained in Chapter 5 with the results without P16 (criteria still met)'),
    ('UAT', 'No administrator in the UAT', D, 'Stated as a limitation in Chapters 5 and 6'),
]


def build(path):
    d = Document(); d.styles['Normal'].font.size = Pt(9.5)
    d.add_heading('Supervisor comments: checklist', 1)
    done = sum(1 for r in ROWS if r[2].startswith('✅'))
    d.add_paragraph(f'{len(ROWS)} comments: {done} done or already correct, '
                    f'{sum(1 for r in ROWS if r[2].startswith("➖"))} optional and not needed, '
                    f'{sum(1 for r in ROWS if r[2].startswith("👤"))} for the student.')
    t = d.add_table(rows=1, cols=4); t.style = 'Table Grid'
    for c, h in zip(t.rows[0].cells, ['Source', 'Comment', 'Status', 'What was done']):
        c.text = h; c.paragraphs[0].runs[0].bold = True
    for r in ROWS:
        for c, v in zip(t.add_row().cells, r):
            c.text = v
    d.save(path)
    print('saved', path, done, '/', len(ROWS))


if __name__ == '__main__':
    build(sys.argv[1])
