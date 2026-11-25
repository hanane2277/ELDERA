# Builds the FYP2 thesis from the FYP1 thesis file, chapter by chapter.
# The FYP1 document is copied; only the paragraphs listed for each finished chapter are changed or added, so all other text,
# formatting, numbering and pictures stay exactly as in FYP1. New texts are the student's humanized versions.
#   python build_thesis.py <output.docx>
import copy, re, sys, zipfile
from lxml import etree

SRC = r'C:/Users/GPC/OneDrive/Desktop/FYP2/FYP1_final/5 chapters+SDD+SRS+STD.docx'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: f'{{{W}}}{t}'


class Thesis:
    def __init__(self):
        self.z = zipfile.ZipFile(SRC)
        self.doc = etree.fromstring(self.z.read('word/document.xml'))
        self.num = etree.fromstring(self.z.read('word/numbering.xml'))
        self.body = self.doc.find(q('body'))
        self.el = list(self.body)          # FYP1 paragraph numbers (1-based) stay valid while we edit

    def p(self, n):
        return self.el[n - 1]

    @staticmethod
    def text(e):
        return ''.join(t.text or '' for t in e.iter(q('t')))

    def check(self, n, start):
        assert self.text(self.p(n)).strip().startswith(start), (n, self.text(self.p(n))[:80])

    # -------- editing helpers
    @staticmethod
    def _clear_runs(e, keep=0):
        runs = e.findall(q('r'))
        for r in runs[keep:]:
            e.remove(r)
        for b in e.findall(q('bookmarkStart')) + e.findall(q('bookmarkEnd')) + e.findall(q('proofErr')):
            e.remove(b)
        return runs[:keep]

    @staticmethod
    def _run(text, proto=None, bold=False):
        r = etree.Element(q('r'))
        if proto is not None and proto.find(q('rPr')) is not None:
            rpr = copy.deepcopy(proto.find(q('rPr')))
            for b in rpr.findall(q('b')) + rpr.findall(q('bCs')):
                rpr.remove(b)
            r.append(rpr)
        if bold:
            rpr = r.find(q('rPr'))
            if rpr is None:
                rpr = etree.SubElement(r, q('rPr'))
            etree.SubElement(rpr, q('b')); etree.SubElement(rpr, q('bCs'))
        t = etree.SubElement(r, q('t')); t.text = text
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        return r

    def set_text(self, e, text):
        proto = e.find(q('r'))
        self._clear_runs(e)
        e.append(self._run(text, proto))
        return e

    def replace(self, n, old, new):
        e = self.p(n)
        full = self.text(e)
        assert old in full, (n, old)
        for t in e.iter(q('t')):                      # inside one run: keep all other runs as they are
            if old in (t.text or ''):
                t.text = t.text.replace(old, new); return
        self.set_text(e, full.replace(old, new))

    def append(self, n, sentence):
        e = self.p(n)
        runs = e.findall(q('r'))
        e.append(self._run(' ' + sentence, runs[-1]))

    def item(self, e, label, text):
        """Report Organization item: tab, bold label, text (as in FYP1)."""
        proto = e.findall(q('r'))[-1]
        self._clear_runs(e)
        r = etree.SubElement(e, q('r')); etree.SubElement(r, q('tab'))
        e.append(self._run(label, proto, bold=True))
        e.append(self._run(' ' + text, proto))
        return e

    def clone(self, n, text=None):
        e = copy.deepcopy(self.p(n))
        for a in ('{http://schemas.microsoft.com/office/word/2010/wordml}paraId', '{http://schemas.microsoft.com/office/word/2010/wordml}textId'):
            e.attrib.pop(a, None)
        if text is not None:
            self.set_text(e, text)
        return e

    def new_list(self, like_num_id):
        """A new numbering that restarts at 1, with the same look as an existing list."""
        abstract = next(n.find(q('abstractNumId')).get(q('val')) for n in self.num.findall(q('num')) if n.get(q('numId')) == str(like_num_id))
        new_id = str(max(int(n.get(q('numId'))) for n in self.num.findall(q('num'))) + 1)
        n = etree.SubElement(self.num, q('num')); n.set(q('numId'), new_id)
        a = etree.SubElement(n, q('abstractNumId')); a.set(q('val'), abstract)
        o = etree.SubElement(n, q('lvlOverride')); o.set(q('ilvl'), '0')
        s = etree.SubElement(o, q('startOverride')); s.set(q('val'), '1')
        return new_id

    def save(self, path):
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as out:
            for item in self.z.infolist():
                if item.filename == 'word/document.xml':
                    out.writestr(item, etree.tostring(self.doc, xml_declaration=True, encoding='UTF-8', standalone=True))
                elif item.filename == 'word/numbering.xml':
                    out.writestr(item, etree.tostring(self.num, xml_declaration=True, encoding='UTF-8', standalone=True))
                else:
                    out.writestr(item, self.z.read(item.filename))


# ============================================================================ Chapter 1 (approved 23 Nov 2026)
def chapter1(T):
    for n, s in ((296, 'Problem Background'), (302, 'Project Aim'), (303, 'The aim of this project'), (306, 'To elicit'),
                 (311, 'A complete native'), (312, 'The application will feature'), (313, 'Kotlin will be used'),
                 (314, 'The application will only'), (317, 'There are three'), (323, 'This report is structured'),
                 (324, 'Chapter 1 (Introduction)'), (330, 'Chapter 5 (Conclusion)')):
        T.check(n, s)

    # Change 1 — new section 1.3 Problem Statement after the Problem Background (before Project Aim)
    items = ['Older people can suffer from an incident (for example, a fall or medical issue) and may not receive timely assistance. '
             'This is sometimes due to family members and/or caregivers not being notified promptly. Furthermore, if there is no '
             'internet access then an alert may also not be sent.',
             'Older people can forget to take medication and often family members are unaware if this occurs (World Health '
             'Organization, 2023).',
             'It can be hard for older people to locate appropriate and reliable caregivers (whether for care provision or social '
             'reasons). Current apps also fail to effectively link caregivers to the specific requirements and geographical area of '
             'the older person.',
             'Families can struggle to easily monitor their older relative\u2019s day-to-day health, particularly if they reside a '
             'distance away. Problems are often only discovered once they have already developed into something more severe.',
             'Current older people\u2019s care provision is provided by various different apps. For some older people, these can be '
             'challenging to navigate due to age-related issues such as poor eyesight, lack of digital skills and/or low literacy '
             'levels (Honor, 2023; Papa, 2023; CareZone, 2023; smartpatient GmbH, 2023).']
    aim_heading = T.p(302)
    new = [T.clone(302, 'Problem Statement'),
           T.clone(297, 'Due to the issues above, it was determined that there are challenges for older people; either living alone '
                        'or with insufficient family support. These include:')]
    num_id = T.new_list(21)
    for it in items:
        e = T.clone(306, it)
        e.find(q('pPr')).find(q('numPr')).find(q('numId')).set(q('val'), num_id)
        new.append(e)
    new.append(T.clone(303, 'Therefore, there is a requirement for an easy to use mobile app which links together older people, '
                            'caregivers and families. This should enable prompt assistance to be given, allow for medication to be '
                            'managed and alert families in good time to any potential concerns.'))
    for e in new:
        aim_heading.addprevious(e)

    # Change 2 and 3 — Project Aim
    T.replace(303, 'which will provide', 'which provides')
    T.append(303, 'PSM 2 also includes the addition of a rule based health awareness feature. This takes into account an older '
                  'person\u2019s general mood as well as medication, emergency notifications, application and health data to inform '
                  'family members at an early stage. This in turn allows family members to provide assistance to an older person '
                  'without them having to request this.')

    # Change 4 — Scope paragraph 1 (tense)
    T.replace(311, 'A complete native Android mobile application will be developed for elderly care, which will allow',
              'A complete native Android mobile application was developed for elderly care, which allows')
    T.replace(311, 'These access levels will be established', 'These access levels are established')

    # Change 5 — Scope paragraph 2 (features)
    T.set_text(T.p(312),
               'This app provides a number of capabilities. These are: User Registration and Login (including email enabled password '
               'reset); Request for service; Request for company; an emergency SOS button that also sends an SMS to a nominated '
               'emergency contact when there is no Internet connection; Medication management along with a medication reminder '
               'service; Simple communication functionality; Family overview; Alerts; A care provider review system; A daily '
               'feeling review; Blood pressure and blood glucose logging; and a rule-based AI carer recommendation engine. All '
               'available carers within 10 km are ranked and scored based on their level of experience, their rating and their '
               'distance from the registered older person. Weighting, selection, ranking and ordering procedures are used to '
               'achieve this.')
    # Change 6 — new paragraph after it
    T.p(312).addnext(T.clone(312, 'Furthermore, a \u2018Rule Based\u2019 AI Wellbeing Insight determines a risk score (between 0-100) '
                                  'for older people using data including their emotions, medication compliance, emergency alert '
                                  'history, app activity and health information. This information is presented in easy to '
                                  'understand language. Information is also communicated to family when an individual is assessed '
                                  'as being of medium or high risk, and also if there has been no update from them by 12 noon.'))
    # Change 7 — Scope paragraph 3 (technology)
    T.set_text(T.p(313),
               'The app has been developed using Kotlin together with Jetpack Compose for the UI. It is backed by a Node.js and '
               'Express.js based server. Data is stored and accessed via a MySQL database. Communication between the mobile client '
               'and server is via a RESTful API, which runs over an HTTPS connection. Chat and alerts are facilitated by Socket.IO. '
               'Push notifications are sent using Firebase Cloud Messaging. Furthermore, a conventional client-server architecture '
               'has been implemented. Both the server and database have been hosted on a cloud-based platform, meaning that the app '
               'can be accessed from anywhere.')
    # Change 8 — Scope paragraph 4 (limits)
    T.set_text(T.p(314),
               'This app can only run on Android phones. Although most of it requires an internet connection, the medication '
               'reminders and the emergency SMS also work offline. External medical equipment, further health services or hospitals '
               'and/or complex machine learning technology, have not been incorporated into this app. Furthermore, the artificial '
               'intelligence within this app is restricted to a set of rules that are processed by, and are confined to, the '
               'back-end. Finally, the blood pressure and glucose thresholds that are analysed by the app are basic and are not for '
               'diagnostic purposes, but rather are for domestic use.')

    # Changes 9 to 12 — Project Importance
    T.replace(317, 'will serve as a service', 'serves as a service')
    T.append(318, 'The daily mood check-in and the wellbeing insight also allow families to notice early when their elderly '
                  'relative may need help, even on days when the elderly user does not ask for it.')
    T.append(319, 'The project also applies a second rule-based method, the wellbeing insight, which turns everyday information, '
                  'such as mood answers and missed medicine doses, into an explainable early warning for the family.')
    T.append(320, 'The application was also designed for elderly users with limited reading ability, by using pictures, large '
                  'buttons and a read-aloud function on the main screens.')

    # Changes 13 to 15 — Report Organization
    T.replace(323, 'five chapters', 'six chapters')
    ch5 = T.clone(324)
    T.item(ch5, 'Chapter 5 (Implementation and Testing):',
           'This chapter covers the process by which the Smart Elder Care Mobile Application was developed across four Sprints for '
           'PSM 2. Areas included are the development environment, key modules and screen functionality within the application and '
           'any amendments to the PSM 1 design. Furthermore, it highlights different methods of testing used on the system '
           'including unit and integration testing, black-box testing which involved equivalence partitioning and boundary value '
           'analysis and finally, user acceptance testing.')
    T.p(330).addprevious(ch5)
    T.item(T.p(330), 'Chapter 6 (Conclusion):',
           'This chapter provides a summary of all the results collected during this entire project. The chapter evaluates whether '
           'the goals set forth at the beginning of the project have been met, discusses the limitations associated with the current '
           'system, and provides recommendations as to how to improve or enhance the developed system.')


# ============================================================================ Chapter 2
CH2 = {  # humanized texts from the student (8 and 11 kept as written, approved 25 Nov 2026)
    1: 'PSM 2 then adds functionality to allow for health data entry, a daily emotion survey, a rule-based analysis of wellbeing and '
       'an SMS text message function (for when there is no access to internet), so further enhancing both the family monitoring and '
       'emergency response features of the proposed system.',
    5: 'The new system also includes extra functionality which none of the existing systems combine. This encompasses a ‘wellbeing’ '
       'function that warns the family early, based on an individual’s mood, medication and health. It can also send out text alerts '
       'in situations without access to the internet. Finally, it has voice output so that those who have poor reading ability can '
       'still access information.',
    6: 'The application’s user interface was designed using Jetpack Compose, a Google toolkit which allows native Android interfaces '
       'to be developed using Kotlin. This facilitated the design of large, uniform and easily navigable interfaces suitable for older '
       'people (Google, 2024).',
    8: 'During implementation, availability was changed from a weighted factor into a filter, because only caregivers who are '
       'available and within 10 km of the elderly user are considered, and the remaining weights were adjusted to proximity (42.86%), '
       'rating (35.71%) and experience (21.43%).',
    9: 'This was also applied for the ‘wellbeing’ insight in PSM 2. Rather than a machine learning algorithm (which would require '
       'significant data which is unavailable) the system uses a weighted sum of 5 elements – mood (30), medication (25), emergencies '
       '(15), app engagement (15) and health metrics (15). A score is then calculated from 0-100 and for each of these components, one '
       'simple sentence is displayed so that family members can continually identify the reasons for a person’s low, medium or high '
       'risk rating. Being able to clearly comprehend and have confidence in an alert is particularly important within elderly care '
       '(Pressman & Maxim, 2020).',
    10: 'Alongside the RESTful API, two further technologies were implemented to provide real time communication. Socket.IO maintains an '
        'open bi-directional link between the mobile app and servers, meaning that whilst a mobile device is active chat and notification '
        'messages can be received instantly. If a person loses their network connection, the link will automatically re-connect '
        '(Socket.IO, 2024). Firebase Cloud Messaging (FCM) is another Google free technology which enables Android mobiles to receive push '
        'notifications even when the relevant app is not running (Firebase, 2023). Within the Smart Elder Care Mobile Application, all '
        'notifications are stored in the database. These are then broadcasted simultaneously to both active and inactive mobiles using '
        'Socket.IO and FCM respectively. This method was selected as it is essential that family members and/or carers receive urgent '
        'notifications such as an emergency alert or medicine omission warning in a matter of seconds, irrespective of whether or not '
        'they are running the app.',
    11: 'In the implemented system, passwords are hashed with the bcrypt algorithm (Provos & Mazières, 1999), and the number of login '
        'attempts from one network is limited to prevent password guessing.',
}


def chapter2(T):
    for n, s in ((375, 'Reviewing both'), (377, 'This part presents'), (410, 'It appears from Table 2.1'), (414, 'Kotlin is a modern'),
                 (416, 'Node.js is a free'), (421, 'Machine learning and rule-based'), (422, 'RESTful API and Client'),
                 (423, 'Representational State'), (425, 'The security of'), (458, 'This chapter presented'),
                 (1024, 'Google. (2023). Meet Android'), (1034, 'Pressman'), (1035, 'smartpatient')):
        T.check(n, s)
    assert all(CH2[k] for k in CH2), 'humanized texts missing: ' + str([k for k in CH2 if not CH2[k]])
    T.append(375, CH2[1])                                                                   # 1
    T.replace(377, 'will help to fill', 'helps to fill')                                    # 2
    table = T.p(407)                                                                        # 3: five new rows of Table 2.1
    proto = table.findall(q('tr'))[-1]
    for row in ['Health Readings Tracking (blood pressure, blood sugar)|✓|✓|✗|✗|✓', 'Daily Mood Check-in|✗|Partial|✗|✗|✓',
                'Wellbeing Early Warning for Family|✗|✗|✗|✗|✓', 'Emergency Alert without Internet (SMS)|✗|✗|✗|✗|✓',
                'Read-Aloud and Picture-Based Screens|✗|✗|✗|✗|✓']:
        tr = copy.deepcopy(proto)
        for tc, val in zip(tr.findall(q('tc')), row.split('|')):
            t = list(tc.iter(q('t')))[0]
            t.text = val
            if val not in ('✓', '✗'):                                                       # words: normal font, not the symbol font
                rpr = t.getparent().find(q('rPr'))
                if rpr is not None:
                    t.getparent().remove(rpr)
        table.append(tr)
    T.replace(410, 'would include all of these functions and therefore could potentially provide',
              'includes all of these functions and therefore can provide')                  # 4
    T.append(410, CH2[5])                                                                   # 5
    T.append(414, CH2[6])                                                                   # 6
    T.replace(416, 'the system will continue to execute', 'the system continues to execute')  # 7
    T.replace(421, 'to produce a total score.', 'to produce a total score. ' + CH2[8])      # 8
    para9 = T.clone(421, CH2[9])                                                            # 9: new last paragraph of 2.5.4
    spacing = T.p(431).find(q('pPr'))                                                       # 421 is no longer the last paragraph
    T.p(421).replace(T.p(421).find(q('pPr')), copy.deepcopy(spacing))
    T.p(421).addnext(para9)
    T.p(423).addnext(T.clone(423, CH2[10]))                                                 # 10: new section 2.5.6
    T.p(423).addnext(T.clone(422, 'Real-Time Communication and Push Notifications'))
    T.replace(425, 'stored user credentials in the database.', 'stored user credentials in the database. ' + CH2[11])  # 11
    T.replace(458, 'including Kotlin, Node.js, MySQL, a rule-based AI system, RESTful API architecture, and JWT security',
              'including Kotlin with Jetpack Compose, Node.js, MySQL, rule-based AI, RESTful API architecture, real-time communication '
              'with Socket.IO and Firebase Cloud Messaging, and JWT security')               # 12
    T.p(1024).addnext(T.clone(1024, 'Google. (2024). Jetpack Compose. Google LLC. https://developer.android.com/compose'))  # 13
    T.p(1034).addnext(T.clone(1034, 'Provos, N., & Mazières, D. (1999). A future-adaptable password scheme. Proceedings of the '
                                    '1999 USENIX Annual Technical Conference, FREENIX Track, 81–91.'))
    T.p(1035).addnext(T.clone(1035, 'Socket.IO. (2024). Socket.IO documentation. https://socket.io/docs/v4'))


if __name__ == '__main__':
    T = Thesis()
    chapter1(T)
    chapter2(T)
    T.save(sys.argv[1])
    print('saved', sys.argv[1])
