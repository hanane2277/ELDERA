# Presentation script (Persian instructions, English speech) for the live FYP 2 presentation:
# timing, preparation, the full speech for every slide, the live app demo step by step with a picture of each screen,
# what to do if something fails, and likely questions with answers.
#   python presentation_guide.py <out.docx>
import os
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

GREEN = RGBColor(0x30, 0x47, 0x11)
SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'screenshots')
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


def h(text, size=15, new_page=False):
    p = fa(text, bold=True, size=size); p.runs[0].font.color.rgb = GREEN
    p.paragraph_format.space_before = Pt(12); p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = new_page
    return p


def step(n, text):
    p = fa(f'{n}. {text}'); p.paragraph_format.right_indent = Cm(0.3)
    return p


def show(text):
    # what is on the screen / what to show (Persian, shaded grey)
    p = fa('👁 ' + text); shade(p, 'F1F3EE')
    return p


def say(text):
    # the English speech, left to right, in a shaded box
    p = d.add_paragraph(); r = p.add_run('🗣 ' + text); r.font.name = 'Calibri'; r.font.size = Pt(12)
    p.paragraph_format.left_indent = Cm(0.6); p.paragraph_format.right_indent = Cm(0.6)
    p.paragraph_format.space_after = Pt(8)
    shade(p, 'EEF4E6')
    return p


def shots(files):
    # small phone screenshots side by side: "this is the screen you should see"
    files = [f for f in files if os.path.exists(os.path.join(SHOTS, f))]
    if not files:
        return
    t = d.add_table(rows=1, cols=len(files))
    for c, f in zip(t.rows[0].cells, files):
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(os.path.join(SHOTS, f), width=Cm(3.1))


def qa(q, a):
    p = d.add_paragraph(); r = p.add_run('Q: ' + q); r.bold = True; r.font.name = 'Calibri'; r.font.size = Pt(11.5)
    r.font.color.rgb = GREEN; p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
    p = d.add_paragraph(); r = p.add_run('A: ' + a); r.font.name = 'Calibri'; r.font.size = Pt(11)
    p.paragraph_format.left_indent = Cm(0.5)


# ================================================================ cover
p = fa('متن کامل ارائهٔ زندهٔ FYP 2 — ELDERA', bold=True, size=18); p.runs[0].font.color.rgb = GREEN
fa('این فایل همهٔ چیزی است که برای ارائه لازم دارید، به ترتیب: هر اسلاید و هر صفحهٔ اپ، به این شکل:')
show('کادر خاکستری: چه چیزی روی صفحه است، یا کجا را باید نشان دهید.')
fa('عدد‌ها: دقیقاً روی کدام دکمه بزنید (اسم دکمه همان چیزی است که در اپ نوشته شده).')
say('Green box: what you say, in English.')
fa('لازم نیست متن را کلمه‌به‌کلمه حفظ کنید؛ اگر یک بار بلند بخوانید و تمرین کنید، موقع ارائه راحت می‌گویید. '
   'همین متن اسلایدها در Notes پایین هر اسلاید در PowerPoint هم هست (در Presenter View فقط خودتان می‌بینید).')

# ================================================================ timing
h('۱. زمان‌بندی (حدود ۱۹ دقیقه + سؤال؛ بیشتر وقت برای FYP 2)')
t = d.add_table(rows=1, cols=3); t.style = 'Light Grid Accent 3'
t._tbl.tblPr.append(OxmlElement('w:bidiVisual'))
for c, x in zip(t.rows[0].cells, ['زمان', 'چه چیزی', 'کجا']):
    c.text = x
for a, b, c in [('۲ دقیقه', 'مقدمه و خلاصهٔ کوتاه FYP 1', 'اسلاید 1 تا 5'),
                ('۱۴ دقیقه', 'دموی زندهٔ اپ: سالمند ← مراقب ← خانواده ← ادمین', 'اسلاید 6، بعد emulator'),
                ('۳ دقیقه', 'نتیجهٔ تست‌ها، محدودیت‌ها و کارهای آینده، تشکر', 'اسلاید 7 تا 9'),
                ('باقی وقت', 'سؤال و جواب', 'اسلایدهای Backup 10 تا 15')]:
    r = t.add_row().cells; r[0].text, r[1].text, r[2].text = a, b, c
for row in t.rows:
    for c in row.cells:
        for p in c.paragraphs:
            rtl(p)
fa('اگر گفتند وقت کم است: در دمو قسمت‌های «دارو»، «فشار خون» و «چت» را فقط یک جمله بگویید و رد شوید. '
   'پیشنهاد AI مراقب، SOS و wellbeing را حتماً کامل نشان دهید؛ مهم‌ترین قسمت‌ها هستند.')

# ================================================================ preparation
h('۲. آماده‌سازی')
fa('روز قبل (یک بار کل ارائه را با همین متن تمرین کنید):', bold=True)
step(1, 'Emulator (یا گوشی) را روشن کنید. آدرس سرور اپ باید سرور آنلاین باشد. برای چک کردن: در صفحهٔ ورود روی کلمهٔ ELDERA چند ثانیه نگه دارید؛ باید https://api-production-9d0c289e.up.railway.app باشد.')
step(2, 'اکانت‌ها روی سرور آنلاین: سالمند layla.h ، خانواده dilan.h ، مراقب demo.shilan ، ادمین admin (با رمز جدیدی که خودتان گذاشتید). '
        'رمز بقیه در فایل tools\\screenshots\\test-accounts.local است. رمزها را روی یک کاغذ کنار دستتان داشته باشید.')
step(3, 'با هر اکانت یک بار وارد شوید و ببینید این‌ها هست: برای layla.h حداقل یک دارو و یک فشار خون؛ لینک خانواده بین layla.h و dilan.h؛ '
        'demo.shilan روی Available باشد. اگر چیزی نبود همان روز اضافه کنید، وگرنه داشبورد خانواده و wellbeing خالی می‌آید.')
step(4, 'برای قسمت ادمین: یک اکانت مراقب جدید بسازید (مثلاً demo.newcarer) و تأییدش نکنید، تا ادمین موقع ارائه آن را زنده تأیید کند.')
step(5, 'یک بار هم با layla.h یک SOS بزنید و با dilan.h ببینید رسیده، بعد handled کنید؛ تا مطمئن شوید هشدار کار می‌کند.')
fa('۳۰ دقیقه قبل از ارائه:', bold=True)
step(1, 'Emulator را روشن کنید و اپ را یک بار باز کنید (سرور آنلاین بعد از بیکاری، اولین درخواست را چند ثانیه دیرتر جواب می‌دهد؛ اینطوری بیدار می‌شود).')
step(2, 'با اکانت layla.h وارد شوید و بعد Log out کنید تا صفحهٔ ورود آماده باشد. صدای کامپیوتر را روشن کنید (برای دکمهٔ بلندگوی اپ).')
step(3, 'PowerPoint را باز کنید و روی اسلاید 1 بگذارید. در Zoom/Teams کل صفحه (Entire screen) را share کنید تا بین PowerPoint و emulator فقط با Alt+Tab جابه‌جا شوید.')
step(4, 'نوتیفیکیشن‌های ویندوز و برنامه‌های دیگر را ببندید. لینک ویدیو (youtu.be/p1MThzd4pxo) را در مرورگر باز نگه دارید، برای وقتی که دمو خراب شد.')

# ================================================================ slides 1-6
h('۳. اسلایدهای مقدمه (FYP 1)', new_page=True)

fa('مقدمه کوتاه است (حدود ۲ دقیقه برای ۵ اسلاید) تا بیشتر وقت برای FYP 2 و دمو بماند. روی هر اسلاید فقط همین چند جمله را بگویید و رد شوید.', bold=True)

h('اسلاید 1 — عنوان (۱۵ ثانیه)', 13)
show('اسم پروژه، اسم شما، سوپروایزر.')
say('Good morning. I am Hanane Mohsen Molla Mirzaie, and my project is ELDERA, a smart elderly care system using AI, '
    'supervised by Mr. Sasan Sarbast. I will briefly recap FYP 1, then spend most of the time on the live application.')

h('اسلاید 2 — مسئله (۳۰ ثانیه)', 13)
show('با موس به دو میلهٔ بالای نمودار اشاره کنید.')
say('Many older people live alone, far from their children. In my FYP 1 survey, the biggest challenges were emergencies and medicines. '
    'Existing apps each cover only one need, so ELDERA brings them together in one app.')

h('اسلاید 3 — هدف‌ها و کاربران (۲۰ ثانیه)', 13)
show('چهار کارت نقش سمت راست.')
say('The objectives were to gather the requirements, design, develop and test the app. It has four users: '
    'the elderly user, the family member, the caregiver and the administrator.')

h('اسلاید 4 — FYP 1 (۲۰ ثانیه)', 13)
show('عدد 28 و use case diagram.')
say('I used Scrum. In FYP 1, Sprint 0, I wrote the requirements as twenty-eight use cases and designed a three-layer system: '
    'an Android app, a REST API and a MySQL database.')

h('اسلاید 5 — FYP 2 (۳۰ ثانیه)', 13)
show('چهار Sprint بالا، شش قابلیت جدید پایین.')
say('In FYP 2 I built it in four sprints: accounts, care services, safety, and monitoring. '
    'I also added new features beyond the plan, such as the wellbeing score, SOS by SMS without internet, and mood and health records. '
    'Let me show you all of this in the app.')

h('اسلاید 6 — دموی زنده', 13)
show('چهار کارت: Elderly ← Caregiver ← Family ← Admin. بعد از گفتن این جمله، با Alt+Tab به emulator بروید.')
say('Now I will show you the application running live. I will follow one story through the four users: '
    'an elderly user, Layla, asks for help and sends an emergency alert; a caregiver accepts and completes her request; '
    'her daughter, as the family member, receives the alert and follows her wellbeing; and finally the administrator. '
    'The app is connected to the online server, so this is the same version that the users tested.')

# ================================================================ demo
h('۴. دموی زندهٔ اپ، قدم‌به‌قدم', new_page=True)
fa('قانون کلی: اول دکمه را بزنید، صبر کنید صفحه باز شود، بعد حرف بزنید. آرام کار کنید تا استادها ببینند کجا را می‌زنید. '
   'اسم کاربرها در عکس‌ها ممکن است با اکانت‌های شما فرق کند؛ صفحه‌ها همین‌ها هستند.', bold=True)

h('۴.۱ صفحهٔ ورود و ثبت‌نام (۱ دقیقه)', 13)
shots(['s1-app-login.png', 's1-app-register-role.png', 's1-app-register-form.png'])
show('صفحهٔ ورود را نشان دهید.')
say('This is the login screen. All four users use the same app, and after login each user sees only the screens of their own role. '
    'Users can log in with their email, their phone number or their username, because many elderly people do not remember their email. '
    'If they forget the password, Forgot your password sends a code to their email.')
step(1, 'روی Create an account بزنید.')
show('صفحهٔ «Who are you?» با سه نقش.')
say('A new user first chooses who they are: an elderly user, a caregiver or a family member. '
    'There is no administrator here: administrator accounts are created only by the developer, for security.')
step(2, 'روی Caregiver بزنید تا فرم را ببینند، کمی پایین بروید (ثبت‌نام نکنید).')
say('A caregiver also enters their years of experience and their specialization. A caregiver cannot receive any request '
    'until the administrator checks and approves the account. I will show this approval at the end.')
step(3, 'با دکمهٔ برگشت به صفحهٔ ورود برگردید و با layla.h وارد شوید (Log In).')

h('۴.۲ سالمند: صفحهٔ اصلی، حال امروز، بلندگو (۱ دقیقه)', 13)
shots(['s1-app-elderly-home.png', 's3-app-notifications.png'])
show('صفحهٔ اصلی سالمند: دکمهٔ قرمز Emergency Alert، سؤال «How do you feel today?» و دکمه‌های Quick actions.')
say('This is the home screen of the elderly user. It was designed for older people: large buttons, a picture on every button, '
    'short words and strong colours. At the top is the emergency button, and below are the quick actions.')
step(1, 'زیر «How do you feel today?» روی یکی بزنید (مثلاً Okay).')
say('Every day the app asks: how do you feel today? She answers with one tap: good, okay or not well. '
    'Her family sees the answer, and it is also used in the wellbeing score that I will show later.')
step(2, 'روی دکمهٔ بلندگو (🔊) یکی از ردیف‌ها بزنید و بگذارید بخواند.')
say('Many older people have weak eyesight, so most screens have a speaker button that reads the text aloud. '
    'Forms and chat also accept voice typing, so she can speak instead of type.')
step(3, '(اختیاری) زنگوله بالای صفحه را بزنید و Notifications را نشان دهید، بعد برگردید.')

h('۴.۳ سالمند: درخواست خدمت و پیشنهاد AI مراقب (۳ دقیقه — مهم‌ترین قسمت)', 13)
shots(['s2-app-request-form.png', 's2-app-summary.png', 's2-app-recommendations.png'])
step(1, 'روی Request Service بزنید.')
say('Now Layla needs help at home, so she requests a service. She chooses what kind of help she needs, the day, the time and how long. '
    'Her address is filled in from her profile, and she can add a note for the caregiver.')
step(2, 'نوع کمک را انتخاب کنید، روز (Today یا Tomorrow)، ساعت و مدت را بزنید. اگر خواستید در Note بنویسید یا با میکروفون بگویید.')
step(3, 'روی Find a caregiver بزنید.')
show('صفحهٔ «Is this right?» — خلاصهٔ درخواست.')
say('Before sending, the app shows a summary and asks: is this right? This prevents mistakes, which is important for elderly users.')
step(4, 'روی Yes, send بزنید.')
show('صفحهٔ «Recommended caregivers»: کارت‌ها با Score، فاصله (km)، ستاره و سال تجربه. «Best match» بالای اولی است. روی همین صفحه بمانید و توضیح دهید.')
say('This is the AI part of the project: the caregiver recommendation. It works in two steps.')
say('First, it filters: it keeps only caregivers who are approved by the administrator, who are available, who are free at that time, '
    'and who are within ten kilometres of her address. The distance is calculated from the GPS location with the Haversine formula.')
say('Second, it scores each caregiver from zero to one hundred: distance counts for about forty-three percent, the rating for thirty-six percent, '
    'and experience for twenty-one percent. These weights come from the priorities in my FYP 1 survey. '
    'The best match is shown first, and she can see why: the distance, the stars and the years of experience.')
say('The recommendation is explainable: the elderly user and her family can understand why a caregiver is suggested. '
    'If the chosen caregiver declines or does not answer in time, the request is forwarded automatically to the next caregiver in the list.')
step(5, 'روی Listen یکی از کارت‌ها بزنید تا بخواند (اختیاری)، بعد روی دکمهٔ Choose زیر مراقب اول (demo.shilan) بزنید و در پنجرهٔ تأیید، تأیید کنید.')
say('She chooses the caregiver, and the caregiver gets a notification immediately.')
step(6, 'به صفحهٔ اصلی برگردید و My Requests را باز کنید.')
shots(['s2-app-my-requests.png', 's2-app-request-waiting.png'])
say('In My Requests she can follow the status of each request: waiting for the caregiver, accepted, in progress or completed.')

h('۴.۴ سالمند: دارو (۱ دقیقه)', 13)
shots(['s3-app-med-list.png', 's3-app-med-form.png', 's3-app-med-fullscreen.png'])
step(1, 'به صفحهٔ اصلی برگردید و روی Medication بزنید.')
say('Here she manages her medicines. Each medicine has the amount, how to take it, and the times of the day.')
step(2, '(اختیاری) روی Add a medicine بزنید، فرم را نشان دهید و برگردید (یا Save کنید).')
say('At each time the phone shows a full-screen reminder, even without internet, with two buttons: I took it, or snooze for fifteen minutes. '
    'If she misses a dose, her family receives a notification. Her family, and her caregiver during a service, can also manage her medicines.')

h('۴.۵ سالمند: My Health — فشار خون و قند (۱ دقیقه)', 13)
shots(['cr41-app-my-health.png', 'cr41-app-add-reading.png', 'cr41-app-chart.png'])
step(1, 'به صفحهٔ اصلی برگردید و روی My Health بزنید.')
say('In My Health she records her blood pressure and blood sugar after she measures them.')
step(2, 'روی Add کنار Blood pressure بزنید، یک عدد وارد و Save کنید (یا فقط فرم را نشان دهید). بعد نمودار را نشان دهید.')
say('A reading outside the normal range is marked in red, and the chart shows the last thirty days. '
    'Her family can see these readings too, and abnormal readings are part of the wellbeing score.')

h('۴.۶ سالمند: چت (نیم دقیقه)', 13)
shots(['s3-app-chat-contacts.png', 's3-app-chat-elderly.png'])
step(1, 'روی Chat بزنید، یک نفر (dilan.h یا مراقب) را باز کنید و یک پیام کوتاه بفرستید.')
say('Chat works in real time with Socket.IO. She can talk with her family and with her caregiver, by typing or by voice, '
    'and the speaker button reads the messages aloud.')

h('۴.۷ سالمند: SOS (۱.۵ دقیقه — مهم)', 13)
shots(['s3-app-sos-confirm.png', 's3-app-sos-sent.png', 'cr40-app-offline-sms.png'])
step(1, 'به صفحهٔ اصلی برگردید و روی دکمهٔ قرمز Emergency Alert بزنید.')
say('Now the most important feature: the emergency alert.')
step(2, 'دکمهٔ SOS را ۳ ثانیه نگه دارید تا پر شود.')
say('She has to press and hold the button for three seconds. This prevents false alarms if she touches it by accident.')
show('صفحهٔ تأیید ارسال SOS و لیست کسانی که خبر شدند.')
say('The alert is sent immediately to her family members, her current caregiver and available caregivers nearby, with her GPS location. In my tests the server delivered it '
    'in about one tenth of a second. The screen tells her who has been notified, so she knows help is coming.')
say('If there is no internet, the app sends a text message with her location to her emergency contact instead. '
    'And if it was a mistake, she can cancel the alert.')
step(3, 'هشدار را cancel نکنید؛ Log out کنید (آیکون آدم بالای صفحه ← Log out) تا در قسمت خانواده نشانش دهید.')

h('۴.۸ مراقب: پذیرفتن و انجام خدمت (۲ دقیقه)', 13)
shots(['s1-app-caregiver-home.png', 's2-app-availability.png', 's2-app-caregiver-offers.png'])
step(1, 'با demo.shilan وارد شوید.')
say('Now I log in as the caregiver. Her home screen shows her rating, her experience and whether she is available.')
step(2, 'روی Availability بزنید و نشان دهید روشن (On) است، بعد برگردید.')
say('She can turn her availability on or off. Only available caregivers are recommended by the AI. '
    'Her location is used only to find requests near her.')
step(3, 'روی New Requests بزنید و درخواست layla.h را باز کنید.')
shots(['s2-app-caregiver-offer-detail.png', 's2-app-accepted.png', 's2-app-in-progress.png'])
say('Here is the request from Layla: the type of help, the time, the address, the distance and her note. '
    'She has a limited time to answer; if she does not, the request moves to the next caregiver.')
step(4, 'روی Accept بزنید.')
say('She accepts, and Layla and her family are notified.')
step(5, 'My Schedule را باز کنید، درخواست را باز کنید، Start service و بعد Complete service را بزنید.')
say('When she arrives she taps Start service, and when she finishes, Complete service. Each step updates the status for the elderly user and her family. '
    'During the service the caregiver can also see the medicines of the person she is caring for.')
say('After the service is completed, the elderly user rates the caregiver from one to five stars, '
    'and this rating is used by the AI the next time.')
step(6, 'Log out کنید.')

h('۴.۹ خانواده: هشدار SOS، داشبورد، wellbeing (۲.۵ دقیقه — مهم)', 13)
shots(['s3-app-sos-banner-family.png', 's3-app-sos-alert.png', 's3-app-sos-handled.png'])
step(1, 'با dilan.h وارد شوید.')
show('بنر قرمز SOS بالای صفحه.')
say('Now I am the family member, Layla\'s daughter. The SOS alert from her mother is at the top of the screen, '
    'and she also received a push notification on her phone.')
step(2, 'روی بنر قرمز بزنید.')
say('She can see when the alert was sent and where her mother is; the location opens in Maps, and she can call her mother directly.')
step(3, 'روی Mark as handled بزنید و در پنجره Yes, handled را بزنید.')
say('When someone takes care of it, they mark the alert as handled, so the rest of the family knows that someone is already helping.')
step(4, 'به صفحهٔ اصلی برگردید و روی layla.h بزنید تا داشبوردش باز شود.')
shots(['s4-app-family-dashboard.png', 'cr39-app-wellbeing.png', 'cr41-app-family-health.png'])
say('This is the family dashboard. In one screen she sees how her mother feels today, which medicines she has taken, '
    'her service requests, and her latest blood pressure and sugar readings.')
step(5, 'روی قسمت Wellbeing بمانید (یا بازش کنید) و دلیل‌ها را نشان دهید.')
say('This is the second AI feature: the wellbeing score. It looks at the signals the app already collects, the way a careful relative would: '
    'her mood, missed medicines, SOS alerts, whether she has stopped using the app, and abnormal health readings. '
    'It combines them into a score from zero to one hundred, with three levels: low, keep an eye, and high.')
say('The important part is that it explains itself. It does not only show a number; it tells the family why, '
    'for example: she missed two of six medicine doses in the last three days. '
    'It is an early warning for the family, not a medical diagnosis. The family is also alerted when there has been no news from her for too long.')
step(6, '(اختیاری) My Family / Link Elderly را نشان دهید و بگویید چطور لینک می‌شوند.')
say('To follow a relative, the family member sends a link request with the relative\'s username or phone number, '
    'and the elderly user must accept it. This protects her privacy.')
step(7, 'Log out کنید.')

h('۴.۱۰ ادمین (۱ دقیقه)', 13)
shots(['s1-app-admin-pending.png', 's1-app-admin-users.png', 's4-app-admin-requests.png'])
step(1, 'با admin وارد شوید.')
say('Finally, the administrator.')
step(2, 'تب Pending را باز کنید، مراقب جدید (demo.newcarer) را باز کنید و Approve Caregiver را بزنید.')
say('New caregivers wait here. The administrator checks their details and approves them, or rejects them with a reason. '
    'Only after approval can the caregiver receive requests. This keeps the elderly users safe.')
step(3, 'تب Users را نشان دهید (جستجو/فیلتر).')
say('The administrator can search all users, see their details, and deactivate an account if needed.')
step(4, 'تب Requests را نشان دهید و یک درخواست را باز کنید.')
say('And the administrator can follow every service request and its full history. '
    'That was the whole application. Now I will go back to the slides for the testing results.')
step(5, 'با Alt+Tab به PowerPoint برگردید و اسلاید 7 را بیاورید.')

# ================================================================ slides 7-9
h('۵. اسلایدهای پایانی', new_page=True)

h('اسلاید 7 — نتیجهٔ تست‌ها', 13)
show('چهار عدد بزرگ سمت چپ، نمودار سه گروه سمت راست، و کارت Performance پایین.')
say('I tested the system at several levels. First, user acceptance testing with twenty-one real users: seven elderly people, '
    'eight family members and six caregivers. Eighty-three point three percent of the tasks were completed without any help, '
    'and every task was completed in the end. The target was eighty percent. As the chart shows, elderly users did best, with eighty-seven percent.')
say('The participants also filled in the System Usability Scale. The mean score was eighty-two point one; the target was sixty-eight, '
    'and above eighty is considered excellent.')
say('For functional testing, I designed eighty-eight black-box test cases with equivalence partitioning and boundary value analysis, '
    'and all eighty-eight passed. There are also three hundred and forty-seven automated tests: two hundred and sixty-one on the back end '
    'and eighty-six on Android, and they all pass.')
say('For performance, the slowest request took seventy-two milliseconds, the SOS was delivered within one hundred and eight milliseconds, '
    'and fifty concurrent users sent one thousand requests with no errors.')

h('اسلاید 8 — محدودیت‌ها و کارهای آینده', 13)
show('دو کارت: Limitations سمت چپ، Future work سمت راست.')
say('The project has some limitations. The AI is rule-based: the weights are set by design, not learned from data, '
    'because there was no real data to train a model. The wellbeing score is an early warning, not a medical diagnosis. '
    'The app is Android only and in English only. When the SOS is sent by SMS, the app cannot confirm that it was delivered. '
    'And the user test had twenty-one users over two days, without an administrator.')
say('For future work: compare the rules with machine learning once real data exists, add fall detection and readings from health devices, '
    'build an iOS version and add Kurdish and Arabic, add video calls with family and caregivers, and payment for care services.')

h('اسلاید 9 — تشکر', 13)
show('Thank you و لینک GitHub و ویدیو.')
say('To conclude: ELDERA brings care, safety and company for older people into one application, and it met all its acceptance criteria. '
    'I would like to thank my supervisor, Mr. Sasan Sarbast, for his guidance, and all the participants who tested the app. '
    'The code, the APK and the demo video are available at these links. Thank you for listening; I am happy to answer your questions.')
fa('بعد از این، ساکت شوید و منتظر سؤال بمانید. برای جواب، اسلاید Backup مربوط را بیاورید (پایین را ببینید). '
   'برای پریدن به یک اسلاید در حالت Slide Show: شمارهٔ اسلاید را تایپ کنید و Enter بزنید (مثلاً 11 Enter).')

h('اسلایدهای Backup (فقط اگر پرسیدند)', 13)
t = d.add_table(rows=1, cols=2); t.style = 'Light Grid Accent 3'
t._tbl.tblPr.append(OxmlElement('w:bidiVisual'))
t.rows[0].cells[0].text = 'اسلاید'; t.rows[0].cells[1].text = 'برای کدام سؤال'
for a, b in [('10', 'use case diagram، include / extend'), ('11', 'sequence diagram درخواست خدمت (UC005)'),
             ('12', 'sequence diagram SOS (UC003)'), ('13', 'معماری سیستم'), ('14', 'دیتابیس (ERD، 16 جدول)'),
             ('15', 'فرمول دو مدل AI')]:
    r = t.add_row().cells; r[0].text, r[1].text = a, b
for row in t.rows:
    for c in row.cells:
        for p in c.paragraphs:
            rtl(p)

# ---------------------------------------------------------------- problems
h('۶. اگر چیزی خراب شد', new_page=True)
for a, b in [('اپ «Cannot reach the ELDERA server» می‌گوید', 'اینترنت را چک کنید و Try again بزنید. سرور آنلاین گاهی چند ثانیه طول می‌کشد. اگر نشد: بگویید «the online server is not responding, I will show the same flow in my recorded demo» و ویدیو را از همان قسمت پخش کنید.'),
             ('Emulator هنگ کرد', 'emulator را ببندید و از Android Studio دوباره (Cold Boot) روشن کنید؛ تا آن موقع اسلایدهای نتیجه را ارائه دهید.'),
             ('لیست مراقب پیشنهادی خالی بود', 'یعنی هیچ مراقب آزاد/نزدیک در آن ساعت نیست. ساعت دیگری انتخاب کنید یا در اکانت مراقب Availability را روشن کنید. این را هم می‌توانید مثبت توضیح دهید: «the filter works: no caregiver is free at that time».'),
             ('رمز را فراموش کردید', 'Forgot your password در صفحهٔ ورود (کد به ایمیل می‌آید) — یا از قبل رمزها را جایی کنار دستتان داشته باشید.')]:
    fa('• ' + a, bold=True); fa(b)

# ---------------------------------------------------------------- Q&A
h('۷. سؤال‌های احتمالی و جواب‌ها', new_page=True)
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

# ---------------------------------------------------------------- questions about the app itself
h('سؤال‌های مربوط به خود اپ (موقع یا بعد از دمو)', 14, new_page=True)
fa('این سؤال‌ها معمولاً وسط دمو یا بعدش پرسیده می‌شوند: «اگر فلان اتفاق بیفتد چه می‌شود؟». جواب‌ها از کد خود اپ گرفته شده است.')

h('درخواست خدمت و مراقب', 13)
qa('What happens if the caregiver does not answer the request?',
   'Each offer has a time limit of thirty minutes. If the caregiver does not answer, or declines, the server forwards the request '
   'automatically to the next caregiver in the stored top-five list. If nobody is left, the elderly user is told that no caregiver is available.')
qa('What if no caregiver is available?',
   'The app says that no caregiver is free near her at that time and suggests choosing another time. Nothing is sent to anybody.')
qa('Can two elderly users book the same caregiver at the same time?',
   'The recommendation removes caregivers who are already booked at an overlapping time, so a busy caregiver is not offered. '
   'The server also uses status checks so that one request can never be accepted by two caregivers.')
qa('How do you know the caregiver\'s location?',
   'When the caregiver turns on availability, the phone sends the GPS location; it is used only to calculate the distance to requests. '
   'The elderly user\'s address location is taken when she makes the request.')
qa('How do you make sure a caregiver is trustworthy?',
   'A caregiver cannot receive requests until the administrator checks the account and approves it. After each service the elderly user rates '
   'the caregiver, and the rating affects future recommendations. In a real deployment the administrator would also check documents such as certificates.')
qa('What is the difference between Request Service and Companionship?',
   'Request Service is for practical help, such as home care, shopping or a hospital visit. Companionship is for someone to spend time with her, '
   'to reduce loneliness. Both use the same AI recommendation.')
qa('Can the elderly user cancel a request?',
   'Yes, before the service starts. After the caregiver starts the service it cannot be cancelled from the app.')

h('SOS', 13)
qa('What if she presses SOS by mistake?',
   'She has to hold the button for three seconds, so a light touch does nothing. If it was still a mistake, she taps "Yes, I am safe" '
   'and everybody who was alerted is told that the alert was cancelled.')
qa('Who receives the SOS?',
   'Three groups: the caregiver working with her now, approved and available caregivers within ten kilometres, and all her approved family members. '
   'They get a push notification and a red banner in the app with her location, and the elderly user sees the list of who was told.')
qa('What if there is no internet?',
   'The app sends a text message with her location to the emergency contact in her profile, using the phone\'s SIM card. '
   'If there is no mobile network either, no alert can leave the phone; that is stated as a limitation.')
qa('Why not call an ambulance automatically?',
   'Calling emergency services automatically could cause false calls, and the numbers differ by country. The family decides; '
   'the alert screen has a button to call the elderly user or the emergency contact directly.')

h('دارو و سلامتی', 13)
qa('Do medicine reminders work without internet?',
   'Yes. The reminders are scheduled on the phone with Android AlarmManager, so they ring even offline, and they are set again after the phone restarts. '
   'The result of each dose is queued and sent to the server when the internet comes back.')
qa('How does the app know a dose was missed?',
   'At the time, a reminder appears with "Taken" or "Snooze 15 min". If there is no answer for fifteen minutes, a second reminder appears; '
   'if there is still no answer after another fifteen minutes, the dose is marked as missed and her family is notified.')
qa('Who can add medicines?',
   'The elderly user, an approved family member, and a caregiver who has an active request with her. Other users cannot see or change them.')
qa('What are the normal ranges for blood pressure and sugar?',
   'Blood pressure is high from 140 over 90 and low below 90 over 60. Blood sugar is low below 70, and high above 130 fasting, '
   'above 180 after a meal, or above 200 at a random time. An abnormal reading notifies the family and counts in the wellbeing score.')
qa('Is the app giving medical advice?',
   'No. It only records readings and marks them as low, normal or high using common reference ranges. It does not diagnose or suggest treatment.')

h('خانواده و wellbeing', 13)
qa('How is a family member linked to an elderly user?',
   'The family member sends a link request with the elderly user\'s username or phone number and the relationship. '
   'The elderly user must accept it; until then the family member cannot see anything. She can remove the link later.')
qa('Can an elderly user have more than one family member?',
   'Yes. Several family members can be linked, and they all receive the alerts and see the dashboard.')
qa('What is the "no news" alert?',
   'If by midday the elderly user has not answered the mood question and has not used the app since midnight, her family gets one alert that day, '
   'so they can call her.')
qa('How often is the wellbeing score calculated?',
   'The server checks every fifteen minutes. When the level becomes high, the family receives a notification with the reasons.')
qa('What if the elderly user does not use the app at all?',
   'Then the no-news alert and the inactivity factor of the wellbeing score warn the family. That is exactly the situation the family needs to know about.')

h('طراحی برای سالمند (accessibility)', 13)
qa('How did you make the app easy for elderly people?',
   'Large text and buttons, a picture on every option, short words, high contrast, a speaker button that reads the text aloud, voice typing, '
   'a confirmation summary before sending, and the most important action, SOS, always at the top of the home screen. '
   'In the user test, elderly users completed eighty-seven percent of the tasks without help, the highest of the three groups.')
qa('What if the elderly user cannot use a smartphone at all?',
   'A family member can still manage her medicines and follow her care from their own phone, but she would need at least the SOS button and reminders. '
   'For people who cannot use a phone at all, a wearable device would be future work.')

h('فنی و امنیت', 13)
qa('How does the app communicate with the server?',
   'Through a REST API over HTTPS using Retrofit, with a JWT token in each request. Chat and live updates such as the SOS banner use Socket.IO, '
   'and notifications when the app is closed use Firebase Cloud Messaging.')
qa('What is the architecture of the Android app?',
   'MVVM: the screens are written in Jetpack Compose, each screen has a ViewModel that holds its state, and repositories talk to the API. '
   'A simple dependency container creates these objects. This separation made the ViewModels easy to unit-test.')
qa('Where is the data stored, and where is the server?',
   'In a MySQL database with sixteen tables. The API and the database run on Railway, a cloud platform, so the app works on any phone with internet. '
   'For development they run in Docker on my laptop.')
qa('How are passwords protected?',
   'They are never stored in plain text: they are hashed with bcrypt. Login is limited to ten attempts in fifteen minutes to stop guessing, '
   'and a reset code is sent by e-mail and is valid for fifteen minutes.')
qa('How long does a login last?',
   'The JWT token is valid for seven days, so elderly users do not have to log in every day. Logging out removes the token from the phone.')
qa('Can a family member see another family\'s data?',
   'No. Every API route checks the role and the relationship: for example, a family member can only read data of an elderly user who accepted the link. '
   'I tested this: all unauthorised requests were refused with an error.')
qa('What about privacy laws, such as personal data protection?',
   'The app collects only the data it needs, location is used only for SOS and distance, family access needs the elderly user\'s consent, '
   'and passwords are hashed. A full legal review, for example against the Malaysian PDPA, would be needed before a real launch.')
qa('What happens if the server is down?',
   'Medicine reminders still work, because they are on the phone, and SOS falls back to SMS. Other features show "Cannot reach the ELDERA server" '
   'with a Try again button. During the availability test, the server answered all 120 checks.')
qa('Can the system handle many users?',
   'In the load test fifty users at the same time sent one thousand requests with no errors, and the slowest took seventy-two milliseconds. '
   'For many more users the API can be run on several servers, because it keeps no state in memory except the live socket connections.')

h('دربارهٔ کار خودتان', 13)
qa('What was the most difficult part?',
   'Making the app really usable for elderly people. The first design was too complex, so I redesigned the screens with larger buttons, pictures '
   'and read-aloud. Technically, the hardest part was the reminders that must work offline and the automatic forwarding of requests.')
qa('What did you change after FYP 1?',
   'I added eight use cases that were missing, for example nobody could create a medicine schedule or set a rating, and I turned availability '
   'from a weight into a filter in the AI. All the changes are recorded as change requests with the reason.')
qa('Is the app ready for real users?',
   'It is a working release, tested by twenty-one real users and available as an APK. Before a public launch it would need a longer field test, '
   'a legal review of privacy, and checking caregiver documents.')


d.save(sys.argv[1]); print('saved')
