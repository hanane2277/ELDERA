# Startup guide (Persian) for the student: how to prepare the laptop and bring up ELDERA for a demo or recording.
#   python startup_guide.py <out.docx>
import sys
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, RGBColor, Cm

d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2)
st = d.styles['Normal']; st.font.name = 'Tahoma'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:cs'), 'Tahoma')


def rtl(p):
    b = OxmlElement('w:bidi'); p._p.get_or_add_pPr().insert(0, b)
    for r in p.runs:
        rp = r._r.get_or_add_rPr(); x = OxmlElement('w:rtl'); rp.append(x)
        r.font.cs_size = Pt(11)
    return p


def fa(text, bold=False, size=None):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold
    if size:
        r.font.size = Pt(size); r.font.cs_size = Pt(size)
    return rtl(p)


def h(text):
    p = fa(text, bold=True, size=14); p.runs[0].font.color.rgb = RGBColor(0x30, 0x47, 0x11)
    p.runs[0].font.cs_bold = True
    return p


def step(n, text):
    return fa(f'{n}. {text}')


def cmd(text):
    p = d.add_paragraph(); r = p.add_run(text); r.font.name = 'Consolas'; r.font.size = Pt(10)
    p.paragraph_format.left_indent = Cm(1)
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), 'F1F3EE'); p._p.get_or_add_pPr().append(sh)
    return p


h('راهنمای آماده‌سازی و اجرای ELDERA')
fa('دو راه برای بالا آوردن اپ هست. برای دمو یا ارائهٔ ساده راه اول کافی است. ویدیو با راه دوم (سرور روی لپ‌تاپ) ضبط شده است.')

h('راه ۱: سرور آنلاین (ساده‌ترین)')
step(1, 'فایل ELDERA-1.0.4.apk را از پوشهٔ ELDERA\\dist روی گوشی اندروید نصب کنید (یا همان نسخه‌ای که نصب است).')
step(2, 'گوشی به اینترنت وصل باشد. اپ را باز کنید و وارد شوید. سرور آنلاین از قبل تنظیم شده است.')
step(3, 'اگر قبلاً آدرس سرور را عوض کرده‌اید: در صفحهٔ ورود روی کلمهٔ ELDERA چند ثانیه نگه دارید، این آدرس را بنویسید و Save بزنید:')
cmd('https://api-production-9d0c289e.up.railway.app')
fa('حساب‌های آنلاین: سالمند layla.h ، خانواده dilan.h ، مراقب‌ها demo.shilan و بقیهٔ demo.* (رمزها در فایل tools\\screenshots\\test-accounts.local هست).')

h('راه ۲: سرور روی لپ‌تاپ (مثل ویدیو)')
fa('هر بار که لپ‌تاپ را روشن می‌کنید، این مراحل را به ترتیب انجام دهید:', bold=True)
step(1, 'Docker Desktop را باز کنید و صبر کنید تا پایین پنجره «Engine running» سبز شود. اگر بعد از ۵ دقیقه روشن نشد، Docker را کامل ببندید (از آیکون کنار ساعت، Quit) و لپ‌تاپ را ری‌استارت کنید.')
step(2, 'PowerShell را باز کنید و دیتابیس را روشن کنید:')
cmd('cd C:\\Users\\GPC\\Projects\\ELDERA\ndocker compose up -d\ndocker ps')
fa('باید eldera-mysql با وضعیت (healthy) دیده شود (ممکن است ۳۰ ثانیه طول بکشد).')
step(3, 'سرور را روشن کنید (این پنجرهٔ PowerShell را تا آخر کار نبندید):')
cmd('cd C:\\Users\\GPC\\Projects\\ELDERA\\backend\nnpm run dev')
fa('برای امتحان، در مرورگر این آدرس را باز کنید؛ باید "status":"ok" بنویسد:')
cmd('http://localhost:3000/api/health')
step(4, 'شبیه‌ساز را روشن کنید: Android Studio ← Device Manager ← کنار Medium Phone API 37 دکمهٔ ▶. صبر کنید تا صفحهٔ اصلی گوشی بیاید. اگر پیام «System UI isn\'t responding» آمد، Close app را بزنید.')
step(5, 'در یک PowerShell دیگر، شبیه‌ساز را به سرور لپ‌تاپ وصل کنید (بعد از هر بار روشن کردن شبیه‌ساز لازم است):')
cmd('& "$env:LOCALAPPDATA\\Android\\Sdk\\platform-tools\\adb.exe" reverse tcp:3000 tcp:3000')
step(6, 'اپ ELDERA را در شبیه‌ساز باز کنید. در صفحهٔ ورود روی کلمهٔ ELDERA (بالای صفحه) چند ثانیه نگه دارید. آدرس را 127.0.0.1 بنویسید، Test connection بزنید تا «Connected to the ELDERA server» بیاید، بعد Save.')
step(7, 'وارد شوید. حساب‌های لپ‌تاپ:')
t = d.add_table(rows=1, cols=3); t.style = 'Table Grid'
for c, x in zip(t.rows[0].cells, ['Role', 'Username', 'Password']):
    c.text = x; c.paragraphs[0].runs[0].bold = True
for row in [('Elderly (Zahra)', 'zahra.a', 'demo password (seed-demo-caregivers.js)'),
            ('Family (Sara)', 'demo.sara', 'demo password'),
            ('Caregiver (Shilan)', 'demo.shilan', 'demo password'),
            ('Caregiver (Rebaz, new)', 'rebaz.k', 'demo password'),
            ('Administrator', 'admin', 'database\\init\\02_seed_admin.sql (comment line)')]:
    for c, x in zip(t.add_row().cells, row):
        c.text = x
fa('«demo password» همان رمزی است که در فایل backend\\scripts\\seed-demo-caregivers.js جلوی PASSWORD نوشته شده.')

h('قبل از ضبط یا ارائه')
for x in ['در ویندوز Do Not Disturb (Focus) را روشن کنید تا اعلان‌ها وسط کار نیایند.',
          'صدای لپ‌تاپ را برای «Read aloud» روشن بگذارید.',
          'اگر SOS می‌زنید، بعدش با حساب Sara آن را «Mark as handled» کنید تا برای دفعهٔ بعد پاک باشد.',
          'برای ضبط تصویر خودتان: رو به نور بنشینید، به دوربین نگاه کنید، صورت وسط تصویر باشد، اتاق ساکت باشد.']:
    p = fa('• ' + x)

h('آخر کار')
step(1, 'در پنجرهٔ سرور Ctrl+C بزنید.')
step(2, 'دیتابیس را خاموش کنید (اختیاری):')
cmd('cd C:\\Users\\GPC\\Projects\\ELDERA\ndocker compose down')
step(3, 'اگر می‌خواهید اپ دوباره به سرور آنلاین وصل شود، آدرس راه ۱ را در تنظیم سرور بگذارید.')
fa('مهم: هیچ‌وقت از docker compose down -v استفاده نکنید، چون همهٔ داده‌های دمو (زهرا، درخواست‌ها، داروها) پاک می‌شود.', bold=True)

d.save(sys.argv[1]); print('saved')
