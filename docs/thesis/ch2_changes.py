# Chapter 2 (FYP2): only the added or updated parts of the FYP1 Chapter 2. Everything else stays exactly as in FYP1.
#   python ch2_changes.py <output.docx>
import sys
from ch1_changes import build

TABLE_ROWS = ['Health Readings Tracking (blood pressure, blood sugar) | ✓ | ✓ | ✗ | ✗ | ✓',
              'Daily Mood Check-in | ✗ | Partial | ✗ | ✗ | ✓',
              'Wellbeing Early Warning for Family | ✗ | ✗ | ✗ | ✗ | ✓',
              'Emergency Alert without Internet (SMS) | ✗ | ✗ | ✗ | ✗ | ✓',
              'Read-Aloud and Picture-Based Screens | ✗ | ✗ | ✗ | ✗ | ✓']

CHANGES = [
    ('1', '2.2.4 Relevance to Proposed System — new sentence at the END of the paragraph', 'Added sentence', None,
     ['During PSM 2, the system was further extended with health readings, a daily mood check-in, a rule-based wellbeing insight '
      'and an emergency text message that is sent when there is no internet, which strengthen the family monitoring and emergency '
      'support of the proposed system.'], 'Features added in PSM 2 (CR-35, CR-39, CR-40, CR-41).', True),

    ('2', '2.3 Review of Similar Systems — first paragraph', 'Tense', 'that the proposed Smart Elder Care Mobile Application will help to fill',
     ['that the proposed Smart Elder Care Mobile Application helps to fill'], 'The system now exists.', False),

    ('3', 'Table 2.1 Comparison Between Existing Systems and Proposed System — five NEW rows at the end of the table '
          '(columns: Feature | CareZone | MyTherapy | Papa | Honor | Proposed System)', 'Added table rows', None, TABLE_ROWS,
     'Features added in PSM 2. CareZone and MyTherapy both offer trackers for blood pressure and blood sugar; MyTherapy has a '
     'wellbeing/symptom diary (marked Partial). No row of the FYP1 table is changed.', False),

    ('4', '2.4 Comparison paragraph after Table 2.1 — last sentence', 'Tense',
     'In contrast, the proposed Smart Elder Care Mobile Application would include all of these functions and therefore could potentially '
     'provide a more inclusive and effective solution for providing elderly care.',
     ['In contrast, the proposed Smart Elder Care Mobile Application includes all of these functions and therefore can provide a more '
      'inclusive and effective solution for providing elderly care.'], 'Built system (future → present).', False),

    ('5', '2.4 Comparison paragraph after Table 2.1 — new sentence at the END', 'Added sentence', None,
     ['In addition, the proposed system offers features that none of the reviewed applications combine: an early-warning wellbeing '
      'insight for the family that is based on daily mood, medicine doses and health readings, an emergency text message when there is '
      'no internet, and read-aloud support for elderly users who cannot read well.'], 'Explains the new rows of Table 2.1.', True),

    ('6', '2.5.1 Kotlin and Android Development — new sentence at the END', 'Added sentence', None,
     ['The user interface of the application was built with Jetpack Compose, the modern toolkit from Google for building native Android '
      'screens directly in Kotlin code, which made it easier to create large, consistent and accessible screens for elderly users '
      '(Google, 2024).'], 'Jetpack Compose was chosen in PSM 2 (CR-18). New reference: Google (2024).', True),

    ('7', '2.5.2 Node.js and Express.js — last sentence', 'Tense',
     'The non-blocking nature of Node.js means that the system will continue to execute with no loss of performance',
     ['The non-blocking nature of Node.js means that the system continues to execute with no loss of performance'], 'Future → present.', False),

    ('8', '2.5.4 Rule-Based Artificial Intelligence Recommendation System — new sentence after "...to produce a total score."', 'Added sentence', None,
     ['During implementation, availability was changed from a weighted factor into a filter, because only caregivers who are available '
      'and within 10 km of the elderly user are considered, and the remaining weights were adjusted to proximity (42.86%), rating '
      '(35.71%) and experience (21.43%).'], 'CR-04.', True),

    ('9', '2.5.4 Rule-Based Artificial Intelligence Recommendation System — NEW paragraph at the end of the section', 'Added paragraph', None,
     ['The same rule-based approach was used for the wellbeing insight added in PSM 2. Instead of a machine learning model, which would '
      'need a large amount of training data that was not available, the system combines five factors with fixed weights: mood (30), '
      'medicine doses (25), emergency alerts (15), use of the application (15) and health readings (15). The result is a risk score from '
      '0 to 100 with one plain sentence for each factor, so that family members can always see why the score is low, medium or high. '
      'This explainability is important in elderly care, where families need to understand and trust a warning before acting on it '
      '(Pressman & Maxim, 2020).'], 'CR-39.', True),

    ('10', 'NEW section 2.5.6 Real-Time Communication and Push Notifications — after 2.5.5 RESTful API and Client-Server Architecture '
           '(Authentication and Security Technologies becomes 2.5.7)', 'New section',
     None,
     ['Besides the RESTful API, two technologies were used to deliver messages and alerts to users without delay. Socket.IO is a library '
      'that keeps a two-way connection open between the mobile application and the server, so that chat messages and notifications '
      'arrive immediately while the application is open, and the connection is restored automatically when the network returns '
      '(Socket.IO, 2024). Firebase Cloud Messaging (FCM) is a free service from Google that delivers push notifications to Android '
      'phones even when the application is closed (Firebase, 2023). In the Smart Elder Care Mobile Application, every notification is '
      'stored in the database, sent at once through Socket.IO to the phones that are connected, and sent through FCM to the phones that '
      'are not. This combination was chosen because an emergency alert or a missed-medicine warning must reach family members and '
      'caregivers within seconds, whether or not they have the application open.'],
     'Socket.IO and FCM were used in PSM 2 (CR-09, CR-11). New reference: Socket.IO (2024).', True),

    ('11', '2.5.6 (now 2.5.7) Authentication and Security Technologies — new sentence after "...stored user credentials in the database."',
     'Added sentence', None,
     ['In the implemented system, passwords are hashed with the bcrypt algorithm (Provos & Mazières, 1999), and the number of login '
      'attempts from one network is limited to prevent password guessing.'], 'CR-16. New reference: Provos & Mazières (1999).', True),

    ('12', '2.7 Chapter Summary — sentence about technologies', 'Updated (words added)',
     'The technologies selected for the proposed system, including Kotlin, Node.js, MySQL, a rule-based AI system, RESTful API '
     'architecture, and JWT security, were reviewed and justified.',
     ['The technologies selected for the proposed system, including Kotlin with Jetpack Compose, Node.js, MySQL, rule-based AI, RESTful '
      'API architecture, real-time communication with Socket.IO and Firebase Cloud Messaging, and JWT security, were reviewed and '
      'justified.'], 'Matches the new sections.', False),

    ('13', 'References — three NEW entries (alphabetical order)', 'Added references', None,
     ['Google. (2024). Jetpack Compose. Google LLC. https://developer.android.com/compose',
      'Provos, N., & Mazières, D. (1999). A future-adaptable password scheme. Proceedings of the 1999 USENIX Annual Technical Conference, '
      'FREENIX Track, 81–91.',
      'Socket.IO. (2024). Socket.IO documentation. https://socket.io/docs/v4'],
     'For changes 6, 10 and 11.', False),
]

if __name__ == '__main__':
    build(sys.argv[1], 'Chapter 2', CHANGES)
    print('saved', sys.argv[1])
