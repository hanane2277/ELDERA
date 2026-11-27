# Chapter 6 of the FYP2 thesis = the FYP1 Chapter 5 "Conclusion" (called from build_thesis.py).
# Humanized texts from the student (27 Nov 2026), with meaning fixes marked "fix". Changes 1, 3, 4 and 13 were not humanized,
# so the texts of ch6_changes.py are kept (as agreed for Chapter 4); changes 2 and 7 were small edits.
import copy
from lxml import etree
from chapter4 import q

CH6 = {
    '3': 'In PSM 2, the user acceptance testing with 21 representative users confirmed that the implemented system meets these requirements.',
    '4': 'During PSM 2, the design was extended to twenty-eight use cases and sixteen database tables, as described in Chapter 4.',
    '5': 'The above was achieved through the four Sprints within PSM 2. The app was developed using Kotlin and Jetpack Compose, a Node.js '
         'and Express.js server and a MySQL database. All the required modules were developed and the rule-based AI caregiver '
         'recommendation was also produced. Further functionality was then included, which comprised a rule-based wellbeing insight, '
         'an offline SMS alert and health readings (Chapter 5). Finally, the app was hosted on a cloud service and exported as an '
         'Android APK. Consequently, Objective #3 has been successfully fulfilled.',
         # fix: "AI advisor" -> caregiver recommendation; "health insight" -> wellbeing insight; "health monitoring" -> health readings
    '6': 'Furthermore, the system successfully passed 261 automated back-end, 86 Android and 88 black-box tests. Within user acceptance '
         'testing, 83.3 % of tasks were successfully performed independently by 21 older people, their families and carers. No task '
         'was left undone and the mean System Usability Scale score obtained was 82.1, which is higher than the average score of 68. '
         'Thus, Objective #4 has been successfully met.',                              # fix: "No tasks were missed"
    '8a': 'This uses a rule-based AI approach. It is given a set of parameters relating to each caregiver (their rating, experience and '
          'location), together with an availability parameter that filters the results.',   # fix: "area of work" -> location
    '8b': 'Similarly, the wellbeing insight has also had its weights and limits defined as rules. This has not, however, been validated '
          'against actual clinical results.',                                           # fix: "wellbeing intelligence", "maximum values"
    '9': 'Whilst most services can only be accessed via an internet connection, the medication reminders and the emergency SMS can also '
         'be used without one. Therefore, individuals living in more rural or remote locations may still experience issues accessing '
         'certain services if they suffer from poor or inconsistent internet connectivity.',
    '10': 'This system also lacks links to medical devices. Users have to enter blood pressure and blood glucose levels by hand, and so '
          'the system is unable to track an older person’s physical health in real time. Furthermore, it is designed for domestic '
          'rather than diagnostic purposes. Therefore, it may be restricted in terms of its functionality as an all-encompassing older '
          'person care system.',                                                        # fix: "Patients" -> users
    '11a': 'Limitation 6 – Language of the Application. The app is available in English only, which may be a barrier for some older '
           'people. The pictures and the read-aloud buttons can assist older people who are not highly proficient in English.',
           # fix: the limitation itself was missing
    '11b': 'Limitation 7 – Extent of User Acceptance Testing. 21 users took part in the testing over a two-day period in one '
           'geographical area. Further research with a greater number of users would be necessary to assess continued app usage, '
           'together with the reliability of the wellbeing notifications.',
    '12': 'The system should also be adapted to further languages (for example, Kurdish and Arabic), enabling more elderly people to '
          'engage with it in their preferred language. In addition, an iOS version should be developed to support iPhone users. '
          'Furthermore, enabling elderly people to communicate with family members or caregivers through video will add a more personal '
          'element to interaction. Within the app, payment for care services can then be implemented to finalise the care booking '
          'procedure. Moreover, fall detection using the sensors of the phone or a wearable sensor, as well as automatically reading '
          'blood pressure and glucose levels from connected health monitors, would allow the system to recognise emergency situations '
          'even if the elderly person is unable to activate the SOS button. Lastly, once sufficient genuine data has been obtained, the '
          'rule-based recommendation and wellbeing models can be compared with machine learning models. Also, based on the user '
          'acceptance test results, the explanation of an individual’s wellbeing score could be made clearer.',
          # fix: "charging for care"; fall detection was missing; "rule-based and wellbeing models ... analysed alongside"
}


def chapter6(T):
    for n, s in ((993, 'The purpose of this chapter'), (995, 'This part discusses'), (996, 'Objective #1'), (997, 'Objective #2'),
                 (998, 'Objective #3'), (999, 'Objective #4'), (1000, 'Project Limitations'), (1001, 'Limitations were identified'),
                 (1002, 'Limitation 1'), (1004, 'Limitation 3'), (1005, 'Limitation 4'), (1006, 'Limitation 5'),
                 (1007, 'Chapter Summary'), (1008, 'This chapter presented the conclusion')):
        T.check(n, s)

    def append(n, text):
        e = T.p(n); runs = e.findall(q('r'))
        sep = '' if T.text(e).endswith(' ') else ' '
        e.append(T._run(sep + text, runs[-1]))

    # 1
    T.replace(993, 'This chapter will begin with', 'This chapter begins with')
    T.replace(993, 'This will be followed with an assessment of the limitations found as a result of Sprint 1 and Sprint 2 of the Scrum '
                   'development methodology.', 'This is followed by an assessment of the limitations of the developed system.')
    T.replace(993, 'Finally, it will conclude with', 'It then proposes future work, and finally concludes with')
    # 2
    T.replace(995, 'as it relates to both Sprint 1 (requirements and planning) and Sprint 2 (system design) of the Scrum development '
                   'methodology.', 'as it relates to both PSM 1 (requirements analysis and design) and the four development Sprints of '
                                   'PSM 2 (implementation and testing).')
    # 3, 4
    T.replace(996, 'Therefore, Objective #1 was successfully completed.', CH6['3'] + ' Therefore, Objective #1 was successfully completed.')
    T.replace(997, 'Thus, Objective #2 was successfully completed.', CH6['4'] + ' Thus, Objective #2 was successfully completed.')
    # 5, 6
    T.replace(998, 'The third goal of this project is to create', 'The third goal of this project was to create')
    T.replace(998, 'As stated above, Objective #3 will be fulfilled during Sprint 3 of the Scrum methodology in PSM 2 utilizing the '
                   'detailed design specifications developed during this phase.', CH6['5'])
    T.replace(999, 'The fourth goal of this project is to evaluate', 'The fourth goal of this project was to evaluate')
    T.replace(999, 'As indicated previously, Objective #4 will also be fulfilled during Sprint 4 of the Scrum methodology in PSM 2 after '
                   'completing the Implementation Phase of the project.', CH6['6'])
    # 7
    T.set_text(T.p(1001), 'Limitations were identified during the development and testing of the Smart Elder Care Mobile Application '
                          'Project, and are addressed in this section.')
    # 8
    T.replace(1002, 'The proposed system will employ Rule-Based Artificial Intelligence (AI) methodology utilizing a predefined list of '
                    'factors including caregiver rating, experience, availability, and location.', CH6['8a'])
    append(1002, CH6['8b'])
    # 9, 10
    T.replace(1004, 'To properly function, the proposed system requires an active, ongoing internet connection at all times. Since there '
                    'are no capabilities for offline utilization within the proposed system, poor quality or unstable internet '
                    'connections may limit utilization of the application by elderly users that reside in rural or remote areas.', CH6['9'])
    T.replace(1005, 'The proposed system does not currently include integration with other types of medical equipment and hardware '
                    'systems. Therefore, the proposed system will not have the capability to monitor physical health indicators of '
                    'elderly users in real-time; this may limit its overall utility as a complete elderly care solution.', CH6['10'])
    # 11: new limitations; the last one keeps the section's closing spacing
    l6, l7 = T.clone(1006, CH6['11a']), T.clone(1006, CH6['11b'])
    T.p(1006).replace(T.p(1006).find(q('pPr')), copy.deepcopy(T.p(1005).find(q('pPr'))))
    l6.replace(l6.find(q('pPr')), copy.deepcopy(T.p(1005).find(q('pPr'))))
    T.p(1006).addnext(l6); l6.addnext(l7)
    # 12: new section before the Chapter Summary
    T.p(1007).addprevious(T.clone(1000, 'Future Work'))
    T.p(1007).addprevious(T.clone(1006, CH6['12']))
    # 13
    T.replace(1008, 'through the requirements analysis and design phases of the project.',
              'through the requirements analysis and design in PSM 1 and the implementation and testing in PSM 2.')
    T.replace(1008, 'will be addressed during the PSM 2 phase of the project.',
              'were achieved in PSM 2 through the developed application, the automated and black-box tests, and user acceptance '
              'testing with 21 users.')
    T.replace(1008, 'five key limitations identified during the requirements analysis and design phases of the project.',
              'seven key limitations of the system.')
    T.replace(1008, 'the requirement for an active internet connection,', 'the requirement for an internet connection for most functions,')
    T.replace(1008, 'and the limited sample size of the requirements elicitation survey.',
              'the limited sample size of the requirements elicitation survey, the English-only interface and the limited scale of the '
              'user acceptance testing.')
    append(1008, 'Finally, future work was proposed, including more languages, an iOS version, video calls, payments, fall detection '
                 'and the connection of medical devices.')
    # References start on a new page (FYP1 relied on empty lines, which no longer suffice after the longer summary)
    T.check(1011, 'References')
    brk = T.clone(1010, ''); r = etree.SubElement(brk, q('r')); b = etree.SubElement(r, q('br')); b.set(q('type'), 'page')
    T.p(1011).addprevious(brk)
    print('Chapter 6: done')


def review_fixes(T):
    """FYP1 errors found in the final check of Chapters 1-6 (27 Nov 2026)."""
    # Objective 1: no interviews were carried out, only the survey (CHANGES.md E6)
    T.replace(306, 'through surveys and interviews regarding', 'through a survey regarding')
    # PSM 1 was Sprint 0 (Chapter 3); FYP1 Chapter 4 called the survey "Sprint 1" and the design "Sprint 2" (CHANGES.md E5)
    T.replace(555, 'thirty participants during Sprint 1,', 'thirty participants during PSM 1 (Sprint 0),')
    T.replace(556, 'the application during Sprint 1 of the Scrum development process.',
              'the application during PSM 1 (Sprint 0) of the Scrum development process.')
    T.replace(567, 'were developed during Sprint 2 of the Scrum methodology.',
              'were developed during PSM 1 (Sprint 0) of the Scrum methodology.')
    # tense left over in Chapter 4
    T.replace(558, 'They will have visibility', 'They have visibility')
