# Chapter 1 (FYP2): the parts of the FYP1 Chapter 1 that are added or updated. Everything else stays exactly as in FYP1.
# Writes a Word file the student humanizes; the humanized texts are then put into the thesis template.
#   python ch1_changes.py <output.docx>
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT

CHANGES = [
    # (id, where, kind, FYP1 text or None, FYP2 text, reason, humanize?)
    ('1', '1.3 Problem Statement — NEW section after 1.2 Problem Background (Aim, Objectives, Scope, Importance and Report '
          'Organization become 1.4 to 1.8)', 'New section', None,
     ['Based on the problem background, the following problems were identified for elderly people who live alone or receive '
      'little support from their families:',
      '1. Elderly people who face an emergency at home, such as a fall or a sudden illness, may not receive help in time, because '
      'their family members and caregivers are not informed immediately, and an alert may not be delivered when the phone has no '
      'internet connection.',
      '2. Elderly people may forget or miss their medication, and their family members usually do not know when a dose has been '
      'missed (World Health Organization, 2023).',
      '3. Finding a suitable and trusted caregiver nearby, either for a care service or for companionship, is difficult, and '
      'existing applications do not match caregivers to the needs and location of the elderly user.',
      '4. Family members who live far away have no simple way to follow the daily wellbeing of their elderly relative, and they '
      'often learn about a problem only after it has become serious.',
      '5. Existing elderly care services are spread over several separate applications, which are often difficult to use for '
      'elderly people with poor eyesight, limited technical experience or limited reading ability (Honor, 2023; Papa, 2023; '
      'CareZone, 2023; smartpatient GmbH, 2023).',
      'These problems show the need for a single, easy-to-use mobile application that connects elderly users, caregivers and '
      'family members, provides timely help in emergencies, supports daily medication routines, and warns the family early when '
      'something seems wrong.'],
     'The FYP2 template and the PSM 2 sample thesis have a separate Problem Statement section (correction 11 in CHANGES.md).', True),

    ('2', '1.4 Project Aim — first sentence', 'Tense', 'hereinafter referred to as ELDERA, which will provide a user-friendly, comprehensive and easily-accessible elder care service',
     ['hereinafter referred to as ELDERA, which provides a user-friendly, comprehensive and easily-accessible elder care service'],
     'The application has now been built (future → present).', False),

    ('3', '1.4 Project Aim — new sentence added at the END of the paragraph', 'Added sentence', None,
     ['During PSM 2, the application was also extended with a rule-based wellbeing insight, which combines the daily mood, '
      'medicine doses, emergency alerts, application use and health readings of the elderly user to warn family members early, '
      'so that help can reach the elderly user even when they are not able to ask for it.'],
     'New AI feature added in PSM 2 (CR-39, CR-41).', True),

    ('4', '1.6 Project Scope — paragraph 1', 'Tense',
     'A complete native Android mobile application will be developed for elderly care, which will allow all parties involved in '
     'providing elderly care to access relevant information and support in one location. [...] These access levels will be '
     'established based upon the Role-Based Access Control (RBAC) model.',
     ['A complete native Android mobile application was developed for elderly care, which allows all parties involved in providing '
      'elderly care to access relevant information and support in one location. There are four categories of users and roles to '
      'match the need of each category. Each type of user and role has specific features and access levels. These access levels '
      'are established based upon the Role-Based Access Control (RBAC) model.'],
     'Future → past/present. Middle sentences unchanged.', False),

    ('5', '1.6 Project Scope — paragraph 2', 'Updated',
     'The application will feature the following: User Registration and Authentication; Service Request Management; Companionship '
     'Request Feature; Emergency SOS Alert System; Medication Reminder System; Basic Chat and Communication Function; Family '
     'Monitoring Dashboard; Notification System; and a Rule-Based Artificial Intelligence (AI) Caregiver Recommendation System. '
     'Each caregiver will be ranked and rated on experience, rating, availability, and proximity to registered elders. This '
     'ranking will be accomplished via weighted scoring, filtering, ranking, and prioritization techniques.',
     ['The application features the following: User Registration and Authentication, including password reset by email; Service '
      'Request Management; Companionship Request Feature; Emergency SOS Alert System, which sends a text message (SMS) to the '
      'emergency contact when there is no internet; Medication Management and Reminder System; Basic Chat and Communication '
      'Function; Family Monitoring Dashboard; Notification System; Caregiver Rating; Daily Mood Check-in; Blood Pressure and Blood '
      'Sugar Records; and a Rule-Based Artificial Intelligence (AI) Caregiver Recommendation System. Each caregiver who is available '
      'and within 10 km of the elderly user is ranked and rated on experience, rating, and proximity to the registered elder. This '
      'ranking is accomplished via weighted scoring, filtering, ranking, and prioritization techniques.'],
     'Features added in PSM 2 (CR-07, CR-26, CR-35, CR-38, CR-40, CR-41). Availability became a filter instead of a weight (CR-04).', True),

    ('6', '1.6 Project Scope — NEW paragraph after paragraph 2', 'Added paragraph', None,
     ['In addition, a Rule-Based AI Wellbeing Insight calculates a risk score from 0 to 100 for each elderly user, based on their '
      'mood, missed medicine doses, emergency alerts, application use and health readings. The score is explained in plain '
      'sentences, and family members are alerted when the score is medium or high, or when there has been no news from the '
      'elderly user by midday.'],
     'New AI feature (CR-39).', True),

    ('7', '1.6 Project Scope — paragraph 3', 'Updated',
     'Kotlin will be used to build the application. Node.js and Express.js will be used to create the back end. A MySQL database '
     'will be used as the storage and retrieval mechanism for data. RESTful API calls over HTTPS will be made between the mobile '
     'client and server. The system will use the traditional client-server architecture model.',
     ['Kotlin, with Jetpack Compose for the user interface, was used to build the application. Node.js and Express.js were used to '
      'create the back end. A MySQL database was used as the storage and retrieval mechanism for data. RESTful API calls over '
      'HTTPS are made between the mobile client and server, Socket.IO is used for real-time chat and notifications, and Firebase '
      'Cloud Messaging delivers push notifications. The system uses the traditional client-server architecture model, and the '
      'back end and the database were deployed on a cloud platform, so that the application can be used from any location.'],
     'Tense, plus the technologies added in PSM 2 (CR-09, CR-11, CR-18, CR-43).', True),

    ('8', '1.6 Project Scope — paragraph 4', 'Updated',
     'The application will only operate on the Android operating system. Internet connectivity will be necessary to use the '
     'application. Real-time medical monitoring devices, additional outside healthcare systems or hospitals, or advanced machine '
     'learning algorithms have been excluded from the design of the application. The AI component of the application is limited '
     'to a rule-based methodology contained solely within the logic of the back-end.',
     ['The application operates only on the Android operating system. Internet connectivity is necessary to use the application, '
      'except for medication reminders, which work without internet, and the emergency alert, which is sent as a text message when '
      'there is no internet. Real-time medical monitoring devices, additional outside healthcare systems or hospitals, or advanced '
      'machine learning algorithms have been excluded from the design of the application. The AI components of the application are '
      'limited to rule-based methodologies contained solely within the logic of the back-end. The blood pressure and blood sugar '
      'limits used by the application are simple home-monitoring limits and are not a medical diagnosis.'],
     'Tense; offline reminders and SMS (CR-07, CR-40); two rule-based AI parts; health readings (CR-41).', True),

    ('9', '1.7 Project Importance — paragraph 1, last sentence', 'Tense',
     'The Smart Elder Care Mobile Application will serve as a service and resource to help satisfy those needs.',
     ['The Smart Elder Care Mobile Application serves as a service and resource to help satisfy those needs.'], 'Future → present.', False),

    ('10', '1.7 Project Importance — paragraph 2 (Social), new sentence at the END', 'Added sentence', None,
     ['The daily mood check-in and the wellbeing insight also allow families to notice early when their elderly relative may need '
      'help, even on days when the elderly user does not ask for it.'], 'CR-35, CR-39.', True),

    ('11', '1.7 Project Importance — paragraph 3 (Technical), new sentence at the END', 'Added sentence', None,
     ['The project also applies a second rule-based method, the wellbeing insight, which turns everyday information, such as mood '
      'answers and missed medicine doses, into an explainable early warning for the family.'], 'CR-39.', True),

    ('12', '1.7 Project Importance — paragraph 4 (Practical), new sentence at the END', 'Added sentence', None,
     ['The application was also designed for elderly users with limited reading ability, by using pictures, large buttons and a '
      'read-aloud function on the main screens.'], 'CR-22, CR-23.', True),

    ('13', '1.8 Report Organization — first line', 'Updated', 'This report is structured into five chapters:',
     ['This report is structured into six chapters:'], 'FYP2 report has six chapters.', False),

    ('14', '1.8 Report Organization — NEW item before the Conclusion item', 'Added item', None,
     ['Chapter 5 (Implementation and Testing): This chapter describes how the Smart Elder Care Mobile Application was implemented '
      'during the four development Sprints of PSM 2, including the development environment, the main modules and screens of the '
      'application, and the changes made to the PSM 1 design. It also presents the testing of the system, including unit and '
      'integration testing, black-box testing with equivalence partitioning and boundary value analysis, and user acceptance testing.'],
     'New Chapter 5.', True),

    ('15', '1.8 Report Organization — Conclusion item', 'Updated (number + tense)',
     'Chapter 5 (Conclusion): [...] The chapter will evaluate if the goals set forth at the beginning of the project have been met, '
     'discuss the limitations associated with the current system, and provide recommendations as to how to improve or enhance the '
     'developed system.',
     ['Chapter 6 (Conclusion): This chapter provides a summary of all the results collected during this entire project. The chapter '
      'evaluates whether the goals set forth at the beginning of the project have been met, discusses the limitations associated with '
      'the current system, and provides recommendations as to how to improve or enhance the developed system.'],
     'Conclusion is now Chapter 6; future → present. First sentence unchanged.', False),
]


def build(path, title='Chapter 1', changes=None):
    changes = changes or CHANGES
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(11)
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2)
    d.add_heading(f'{title} — changes for FYP2', 1)
    d.add_paragraph(f'Everything in {title} that is NOT listed here stays exactly as in FYP1. Humanize the texts in the column '
                    '"FYP2 text" for the rows marked YES (new writing). Rows marked "small edit" only change the tense or a number; '
                    'they can be kept as they are.')
    for cid, where, kind, old, new, why, hum in changes:
        d.add_heading(f'Change {cid} — {kind}', 2)
        t = d.add_table(rows=0, cols=2); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        def row(label, text, color=None, bold=False):
            c = t.add_row().cells
            c[0].width, c[1].width = Cm(3.2), Cm(13.8)
            r = c[0].paragraphs[0].add_run(label); r.bold = True
            lines = text if isinstance(text, list) else [text]
            for k, line in enumerate(lines):
                p = c[1].paragraphs[0] if k == 0 else c[1].add_paragraph()
                rr = p.add_run(line); rr.bold = bold
                if color: rr.font.color.rgb = color
        row('Where', where)
        row('FYP1 text', old or '— (nothing; this is new)', RGBColor(0x80, 0x80, 0x80))
        row('FYP2 text', new, RGBColor(0x00, 0x60, 0x20))
        row('Why', why)
        row('Humanize?', 'YES' if hum else 'small edit — optional', bold=True)
    d.save(path)


if __name__ == '__main__':
    build(sys.argv[1])
    print('saved', sys.argv[1])
