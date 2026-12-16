# Presentation guide (Persian, with the English sentences to say) for the live FYP 2 presentation:
# timing, preparation, the live demo step by step, what to do if something fails, and likely questions with answers.
#   python presentation_guide.py <out.docx>
import sys
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

GREEN = RGBColor(0x30, 0x47, 0x11)
d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(1.8)
st = d.styles['Normal']; st.font.name = 'Tahoma'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:cs'), 'Tahoma')


def shade(p, fill):
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), fill); p._p.get_or_add_pPr().append(sh)


def rtl(p):
    p._p.get_or_add_pPr().insert(0, OxmlElement('w:bidi'))
    for r in p.runs:
        r._r.get_or_add_rPr().append(OxmlElement('w:rtl')); r.font.cs_size = r.font.size or Pt(11)
    return p


def fa(text, bold=False, size=None):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold
    if size:
        r.font.size = Pt(size)
    if bold:
        r.font.cs_bold = True
    return rtl(p)


def h(text, size=15):
    p = fa(text, bold=True, size=size); p.runs[0].font.color.rgb = GREEN
    p.paragraph_format.space_before = Pt(12)
    return p


def step(n, text):
    p = fa(f'{n}. {text}'); p.paragraph_format.right_indent = Cm(0.3)
    return p


def say(text):
    # the English sentence to say, left to right, in a shaded box
    p = d.add_paragraph(); r = p.add_run('🗣 ' + text); r.italic = True; r.font.name = 'Calibri'; r.font.size = Pt(11.5)
    p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.right_indent = Cm(0.8)
    shade(p, 'EEF4E6')
    return p


def qa(q, a):
    p = d.add_paragraph(); r = p.add_run('Q: ' + q); r.bold = True; r.font.name = 'Calibri'; r.font.size = Pt(11.5)
    r.font.color.rgb = GREEN; p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
    p = d.add_paragraph(); r = p.add_run('A: ' + a); r.font.name = 'Calibri'; r.font.size = Pt(11)
    p.paragraph_format.left_indent = Cm(0.5)


p = fa('راهنمای ارائهٔ زندهٔ FYP 2 — ELDERA', bold=True, size=18); p.runs[0].font.color.rgb = GREEN
fa('این راهنما سه بخش دارد: آماده‌سازی، دموی زندهٔ اپ قدم‌به‌قدم، و جواب سؤال‌های احتمالی. جمله‌های داخل کادر سبز (🗣) '
   'همان چیزی است که می‌توانید به انگلیسی بگویید؛ لازم نیست کلمه‌به‌کلمه حفظ کنید، فقط ایده را برسانید. '
   'متن اسلایدها هم در Notes هر اسلاید (پایین PowerPoint) آمده است.')

# ---------------------------------------------------------------- timing
h('۱. زمان‌بندی (حدود ۲۰ دقیقه + سؤال)')
t = d.add_table(rows=1, cols=3); t.style = 'Light Grid Accent 3'
t._tbl.tblPr.append(OxmlElement('w:bidiVisual'))
for c, x in zip(t.rows[0].cells, ['زمان', 'چه چیزی', 'اسلاید']):
    c.text = x
for a, b, c in [('۴ دقیقه', 'خلاصهٔ FYP 1: مسئله، هدف‌ها، طراحی، چیزهایی که در FYP 2 اضافه شد', '1 تا 5'),
                ('۱۲ دقیقه', 'دموی زندهٔ اپ: سالمند ← مراقب ← خانواده ← ادمین', '6، بعد emulator'),
                ('۲ دقیقه', 'نتیجهٔ تست‌ها، محدودیت‌ها و کارهای آینده', '7 و 8'),
                ('باقی وقت', 'سؤال و جواب (اسلایدهای Backup 10 تا 15 برای جواب دادن)', '9 تا 15')]:
    r = t.add_row().cells; r[0].text, r[1].text, r[2].text = a, b, c
for row in t.rows:
    for c in row.cells:
        for p in c.paragraphs:
            rtl(p)
fa('اگر وقت کمتر بود، از دمو این‌ها را کوتاه کنید: اضافه کردن دارو، چت و ثبت فشار خون. '
   'SOS و پیشنهاد AI مراقب را حتماً نشان دهید؛ مهم‌ترین قسمت‌ها هستند.')

# ---------------------------------------------------------------- preparation
h('۲. آماده‌سازی')
fa('روز قبل (یک بار کل دمو را تمرین کنید):', bold=True)
step(1, 'Emulator را روشن کنید. آدرس سرور اپ باید سرور آنلاین باشد (الان همین است). برای چک کردن: در صفحهٔ ورود روی کلمهٔ ELDERA نگه دارید؛ باید https://api-production-9d0c289e.up.railway.app باشد.')
step(2, 'اکانت‌ها روی سرور آنلاین: سالمند layla.h ، خانواده dilan.h ، مراقب demo.shilan و ادمین admin (با رمز جدیدی که خودتان گذاشتید). '
        'رمز بقیه در فایل tools\\screenshots\\test-accounts.local است.')
step(3, 'یک بار با هر اکانت وارد شوید و ببینید داده دارد: حداقل یک دارو و یک فشار خون برای layla.h ، و لینک خانواده بین layla.h و dilan.h. اگر نبود، همان روز اضافه کنید تا داشبورد خانواده و امتیاز wellbeing خالی نباشد.')
step(4, 'برای قسمت ادمین: یک اکانت مراقب جدید بسازید (مثلاً demo.newcarer) و تأییدش نکنید، تا موقع ارائه ادمین آن را زنده تأیید کند.')
step(5, 'بهتر است دو دستگاه داشته باشید: گوشی خودتان با APK برای «سالمند» و emulator برای «خانواده/مراقب». '
        'اینطوری SOS را روی گوشی می‌زنید و هشدار را همان لحظه روی emulator نشان می‌دهید (اگر گوشی را با دوربین یا scrcpy نشان می‌دهید). '
        'اگر فقط emulator دارید، بین نقش‌ها Logout و Login کنید؛ هشدار در Notifications دیده می‌شود.')
fa('۳۰ دقیقه قبل از ارائه:', bold=True)
step(1, 'Emulator را روشن کنید و اپ را یک بار باز کنید (سرور آنلاین بعد از مدتی بیکاری، اولین درخواست را چند ثانیه دیرتر جواب می‌دهد؛ با این کار بیدار می‌شود).')
step(2, 'با اکانت layla.h وارد شوید و روی صفحهٔ ورود/خانه بمانید. صدای emulator را روشن کنید (برای دکمهٔ بلندگو).')
step(3, 'در Zoom/Teams: هم پنجرهٔ PowerPoint و هم پنجرهٔ emulator را آماده کنید که سریع بین‌شان share را عوض کنید (یا کل صفحه را share کنید).')
step(4, 'نوتیفیکیشن‌های ویندوز و برنامه‌های دیگر را ببندید. لینک ویدیو (youtu.be/p1MThzd4pxo) را آماده نگه دارید برای وقتی که چیزی خراب شد.')

# ---------------------------------------------------------------- demo
h('۳. دموی زنده، قدم‌به‌قدم')
fa('ترتیب: سالمند ← مراقب ← خانواده ← ادمین. این همان ترتیب اسلاید 6 است.', bold=True)

h('الف) صفحهٔ ورود', 13)
step(1, 'صفحهٔ ورود را نشان دهید.')
say('This is the login screen. All four roles use the same app; after login each user only sees the screens of their own role. '
    'Users can log in with their email, phone number or username, and there is a Forgot Password flow with a code sent by e-mail.')
step(2, 'دکمهٔ Create an account را باز کنید و نقش‌ها را نشان دهید (ثبت‌نام نکنید)، بعد برگردید.')
say('A new user chooses a role. A caregiver also enters experience and specialization, and cannot receive requests until the administrator approves them. '
    'Administrators cannot register in the app; their accounts are created by the developer.')

h('ب) سالمند (layla.h)', 13)
step(1, 'وارد شوید. سؤال «How do you feel today?» را نشان دهید و یکی را انتخاب کنید.')
say('This is the elderly home screen: large buttons, a picture on every option and clear text. Every day the app asks how she feels; '
    'the answer goes to her family and into the wellbeing score.')
step(2, 'دکمهٔ بلندگو کنار یک ردیف را بزنید.')
say('Many elderly users find reading hard, so every row has a speaker button that reads it aloud. Forms and chat also accept voice typing.')
step(3, 'Request Service ← نوع کمک، روز، ساعت، مدت، یادداشت ← Find a caregiver.')
say('She needs help at home, so she requests a service: what kind of help, when, and for how long.')
step(4, 'روی لیست مراقب‌های پیشنهادی بمانید و توضیح دهید. یکی را انتخاب و Send request کنید.')
say('Now the AI recommendation. It first filters caregivers: approved, available, free at that time and within 10 kilometres. '
    'Then it gives each one a score out of 100 from distance, rating and experience, and shows the best match first. '
    'The user sees why: the distance, the stars and the years of experience. If the caregiver declines, the request is forwarded to the next one automatically.')
step(5, 'Medication ← دارو را نشان دهید (یا یکی اضافه کنید).')
say('She manages her medicines: the dose and the times. At each time a full-screen reminder appears with "I took it" or "Remind me in 15 minutes". '
    'If she misses a dose, her family is told.')
step(6, 'My Health ← فشار خون را نشان دهید و نمودار را.')
say('She can record her blood pressure and blood sugar. Readings outside the normal range are marked, and the chart shows the last 30 days.')
step(7, 'Chat را کوتاه نشان دهید.')
say('Chat works in real time with Socket.IO, with her family and her caregiver.')
step(8, 'Emergency Alert ← دکمهٔ SOS را ۳ ثانیه نگه دارید. صفحهٔ «SOS Alert Sent!» و لیست افرادی که خبر شدند را نشان دهید.')
say('In an emergency she presses and holds the SOS button for three seconds, so it cannot be pressed by accident. '
    'Her family and her caregiver get the alert at once with her location. If there is no internet, the app sends a text message instead.')

h('ج) مراقب (demo.shilan)', 13)
step(1, 'Logout ← با demo.shilan وارد شوید (یا روی دستگاه دوم).')
say('This is the caregiver. Her home screen shows her rating, her experience and whether she is available.')
step(2, 'Availability را نشان دهید (روشن/خاموش).')
say('She can turn her availability on or off; only available caregivers are recommended.')
step(3, 'New Requests ← درخواست layla.h ← Accept. بعد در My Schedule: Start service ← Complete service.')
say('Here is the request from the elderly user, with the time, the address, the distance and her note. She accepts it, '
    'and later starts and completes the service. Each step notifies the elderly user and her family.')
step(4, '(اختیاری، اگر وقت هست) دوباره با layla.h وارد شوید و به مراقب ستاره بدهید.')
say('After the service the elderly user or her family rates the caregiver, and this rating is used by the recommendation next time.')

h('د) خانواده (dilan.h)', 13)
step(1, 'با dilan.h وارد شوید. بنر قرمز SOS بالای صفحه را نشان دهید و بازش کنید.')
say('This is the family member. The SOS alert from her mother is here, with the time and her location, which opens in Maps. '
    'The family can mark it as handled so everyone knows someone is taking care of it.')
step(2, 'صفحهٔ سالمند (layla.h) را باز کنید: حال امروز، داروهای امروز، درخواست‌ها، فشار خون.')
say('The family dashboard shows how she feels today, which medicines she took, her requests and her latest health readings.')
step(3, 'روی Wellbeing بمانید و دلیل‌ها را بخوانید.')
say('This is the second AI part: the wellbeing risk score. It combines her mood, missed medicines, SOS alerts, app activity and health readings '
    'into a score from 0 to 100, and it explains itself in sentences such as "missed 4 of 6 doses in the last 3 days". '
    'It is an early warning for the family, not a medical diagnosis. The family is also alerted when there has been no news from her for too long.')

h('هـ) ادمین (admin)', 13)
step(1, 'با admin وارد شوید ← Pending ← مراقب جدید را باز کنید و Approve بزنید.')
say('Finally the administrator. New caregivers wait here until the administrator checks their details and approves or rejects them with a reason.')
step(2, 'Users و Requests را نشان دهید (فیلتر وضعیت).')
say('The administrator can also manage users and follow every service request and its status. That is the whole application. I will now show the test results.')
step(3, 'برگردید به PowerPoint، اسلاید 7.')

# ---------------------------------------------------------------- problems
h('۴. اگر چیزی خراب شد')
for a, b in [('اپ «Cannot reach the ELDERA server» می‌گوید', 'اینترنت را چک کنید و Try again بزنید. سرور آنلاین گاهی چند ثانیه طول می‌کشد. اگر نشد: بگویید «the online server is not responding, I will show the same flow in my recorded demo» و ویدیو را از همان قسمت پخش کنید.'),
             ('Emulator هنگ کرد', 'emulator را ببندید و از Android Studio دوباره (Cold Boot) روشن کنید؛ تا آن موقع اسلایدهای نتیجه را ارائه دهید.'),
             ('لیست مراقب پیشنهادی خالی بود', 'یعنی هیچ مراقب آزاد/نزدیک در آن ساعت نیست. ساعت دیگری انتخاب کنید یا در اکانت مراقب Availability را روشن کنید. این را هم می‌توانید مثبت توضیح دهید: «the filter works: no caregiver is free at that time».'),
             ('رمز را فراموش کردید', 'Forgot your password در صفحهٔ ورود (کد به ایمیل می‌آید) — یا از قبل رمزها را جایی کنار دستتان داشته باشید.')]:
    fa('• ' + a, bold=True); fa(b)

# ---------------------------------------------------------------- Q&A
h('۵. سؤال‌های احتمالی و جواب‌ها')
fa('در FYP 1 درباره use case، sequence diagram و SRS پرسیدند؛ این‌ها اول آمده‌اند. برای جواب دادن، اسلاید Backup مربوط را نشان دهید (اسلاید 10 تا 15). '
   'جواب‌ها کوتاه و به انگلیسی است.')

h('Use case diagram (اسلاید 10)', 13)
qa('How many use cases are there, and what changed from FYP 1?',
   'There are 28 use cases for 4 actors. In FYP 2 I added UC021 Update Service Progress, UC022 Rate Caregiver, UC023 Manage Medication, '
   'UC024 Respond to Link Request, UC025 Record Daily Mood, UC026 View Wellbeing Insight, UC027 Record Health Reading and UC028 Reset Password, '
   'because during development some steps had no use case (for example nobody could create a medicine schedule or set a rating). '
   'All changes are recorded as change requests in CHANGES.md.')
qa('What is the difference between include and extend in your diagram?',
   'Include means the base use case always uses the other one: Request Service always runs Recommend Caregiver. '
   'Extend means optional behaviour under a condition: Reset Password extends Login only when the user has forgotten the password.')
qa('Why are there no arrows between actors and use cases?',
   'In UML an association between an actor and a use case is a plain line; arrows are used for include, extend and generalisation. My supervisor asked for undirected lines.')
qa('Why is the administrator not able to register?',
   'For security. Administrator accounts are created by the developer in the database seed; public registration is only for elderly users, family members and caregivers.')

h('Sequence diagram (اسلاید 11 و 12)', 13)
qa('Explain the sequence diagram for Request Service.',
   'The elderly user fills the form; the app sends a POST request with the JWT token to the API; the server validates it, saves the request '
   'and calls the recommendation engine; the engine filters and scores the caregivers and stores the top five; the app shows the list; '
   'the user chooses one and the caregiver is notified by push and Socket.IO.')
qa('What happens in the SOS sequence when there is no internet?',
   'The app cannot reach the server, so it sends an SMS with the location to the emergency contact through the phone. '
   'The limitation is that the app cannot confirm the SMS was delivered, and with no mobile network at all no alert can leave the phone.')
qa('Why did you not use alt or opt fragments?',
   'The main flow and the alternative flows are shown with separators in each diagram, and the alternatives are written in the use case '
   'descriptions; my supervisor reviewed the diagrams and accepted them. Using alt fragments would be a possible improvement.')

h('SRS و SDD', 13)
qa('What is in your SRS and SDD?',
   'The SRS v2.0 has the 28 use cases with user stories, acceptance criteria, descriptions, sequence and activity diagrams, '
   'and the non-functional requirements. The SDD v2.0 has the architecture, packages, class diagrams, the database design with 16 tables, '
   'the user interface design and the algorithm of the recommendation.')
qa('How do you trace requirements to tests?',
   'Every use case has acceptance criteria with IDs; every test case in the STD names the use case and the criterion it tests, '
   'and the STD has a traceability table.')
qa('What are your non-functional requirements and did you test them?',
   'Performance, SOS delivery time, concurrency, security (access control), availability, usability and compatibility. They were measured: '
   'the slowest request took 72 ms, SOS was delivered within 108 ms, 50 concurrent users sent 1,000 requests with no errors, '
   'all 5 unauthorised requests were refused, and the server answered 120 of 120 availability checks.')

h('AI (اسلاید 15)', 13)
qa('Where is the AI in your project?',
   'Two rule-based models: the caregiver recommendation, which filters and scores caregivers from 0 to 100, and the wellbeing risk score, '
   'which combines mood, missed medicines, SOS, inactivity and health readings. Both explain their result to the user.')
qa('Why rule-based and not machine learning?',
   'There was no real data to train a model, and in care it is important that the result can be explained and tested. '
   'Rules are transparent and I could test them with boundary values, for example the 10 km radius and the score levels. '
   'When enough real data exists, the rules can be compared with a machine learning model; that is in the future work.')
qa('How did you choose the weights?',
   'From the FYP 1 survey priorities: distance first, then rating, then experience. In FYP 1 availability also had a weight; '
   'in FYP 2 it became a filter, so the remaining weights 30, 25 and 15 were re-normalised to 43, 36 and 21 percent. '
   'They are set by design, not learned from data, and this is stated as a limitation.')
qa('Is the wellbeing score a medical diagnosis?',
   'No. It is an early warning for the family based on behaviour; it was not validated clinically, and the app says so.')

h('تست و UAT', 13)
qa('How did you test the system?',
   'At several levels: 261 automated back-end tests with Jest and Supertest on a separate test database, 86 Android unit tests, '
   '88 black-box test cases designed with equivalence partitioning and boundary value analysis (all passed), the non-functional tests, '
   'and a user acceptance test with 21 real users.')
qa('Tell us about the UAT.',
   '21 participants: 7 elderly users, 8 family members and 6 caregivers, on 26 and 27 November 2026. Each did the tasks of their role; '
   '83.3% of the tasks were done without help and every task was completed. The mean SUS score was 82.1, and the acceptance criteria, '
   '80% without help and SUS of at least 68, were both met. No administrator took part, which is a limitation.')
qa('One participant gave a SUS of 0. Why?',
   'That caregiver chose the most negative answer to every question but completed every task without help, so it looks like a misunderstanding '
   'of the questionnaire; I kept it in the results and reported the median, 90, as well.')

h('روش و تکنولوژی', 13)
qa('How did you use Scrum?',
   'Sprint 0 in FYP 1 for requirements, the product backlog and the design; then four sprints in FYP 2: accounts, care services, '
   'communication and safety, and monitoring and release. Each sprint ended with a review where I tested every step and recorded change requests.')
qa('Why Kotlin, Node.js and MySQL?',
   'Kotlin with Jetpack Compose is the modern, recommended way to build native Android apps, and native gives better access to alarms, SMS, '
   'GPS and text-to-speech. Node.js with Express is light and fast for a REST API and works well with Socket.IO for real-time chat. '
   'MySQL fits the relational data: users, requests, links and ratings.')
qa('How is the system secured?',
   'Passwords are hashed with bcrypt, logins use JWT tokens, every API route checks the role (role-based access control), the number of login '
   'attempts is limited, inputs are validated, SQL queries are parameterised, and the online server uses HTTPS.')
qa('What would you do next, or do differently?',
   'Fall detection with the phone sensors and readings from connected health devices, an iOS version, Kurdish and Arabic, video calls, '
   'payment for services, and comparing the AI rules with machine learning once there is real data. I would also test with more users over a longer time, including administrators.')

d.save(sys.argv[1]); print('saved')
