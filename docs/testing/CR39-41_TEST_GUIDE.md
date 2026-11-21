# راهنمای تست ۴ قابلیت جدید (CR-39 تا CR-41)

**قبل از شروع:** Docker روشن باشد، backend در حال اجرا (`npm start` در پوشه `backend`)، emulator روشن و اپ نصب.

**حساب‌ها:** همان حساب‌های قبلی هستند. رمزها در `SPRINT4_TEST_GUIDE.md` (خط ۱۷) نوشته شده‌اند.
- سالمند: `zahra.a`
- خانواده: `demo.sara`
- caregiver: `demo.nasreen`

برای عوض کردن حساب: My Profile → پایین صفحه → **Log Out**.

ستون «نتیجه» را خودتان پر کنید (✅ Pass / ❌ Fail + توضیح).

---

## ۱. هشدار زودهنگام سلامت (Wellbeing, CR-39)

| # | کار | چه باید ببینید | نتیجه |
|---|---|---|---|
| 1.1 | با `demo.sara` وارد شوید → روی کارت **Zahra Ahmed** بزنید | زیر «How they feel» یک کارت **Wellbeing** هست: سطح (مثلاً «Keep an eye»)، عدد امتیاز از ۱۰۰، دلیل‌ها (مثل «Missed 3 of 5 medicine doses…») و ۵ نوار «What the score is made of» (Mood, Medicines, SOS, App use, Health) | |
| 1.2 | Log Out → با `zahra.a` وارد شوید → در کارت «How do you feel today?» روی **Not well** بزنید | گزینه Not well سفید می‌شود و پیام «Thank you…» می‌آید | |
| 1.3 | Log Out → با `demo.sara` وارد شوید → صفحه Zahra | در کارت Wellbeing، نوار **Mood** حالا امتیاز دارد (مثلاً 10/30) و دلیل «Said "Not well" on 1 of the last 3 days» اضافه شده | |
| 1.4 | زنگوله notification‌ها را باز کنید | اگر امتیاز به ۳۰ یا بیشتر رسیده باشد، notification «Keep an eye on Zahra Ahmed» (یا «… may need help») با همان دلیل‌ها هست. با زدن روی آن، صفحه Zahra باز می‌شود | |
| 1.5 | (اختیاری) با `zahra.a` دوباره **Good** را بزنید و با Sara صفحه را refresh کنید (دکمه ↻ بالا) | نوار Mood دوباره صفر می‌شود. یک SOS لغوشده (false alarm) در امتیاز حساب نمی‌شود | |

## ۲. هشدار «خبری نیست» (No news, CR-39)

این هشدار فقط بعد از ساعت ۱۲ ظهر می‌آید، و فقط وقتی سالمند از نیمه‌شب نه اپ را باز کرده و نه mood زده. برای امتحان، این وضعیت را با دو دستور در PowerShell می‌سازیم.

| # | کار | چه باید ببینید | نتیجه |
|---|---|---|---|
| 2.1 | در PowerShell بزنید (حال امروز Zahra پاک می‌شود و آخرین استفاده‌اش «دیروز» می‌شود):<br>`docker exec eldera-mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" eldera -e "DELETE FROM mood_checkin WHERE elderly_id=61 AND checkin_date=CURDATE(); DELETE FROM wellbeing_alert WHERE kind=\"no_news\"; UPDATE users SET last_active_at=DATE_SUB(UTC_TIMESTAMP(), INTERVAL 1 DAY) WHERE user_id=61"'` | پیامی نمی‌دهد (یعنی درست اجرا شد) | |
| 2.2 | backend را یک بار restart کنید: در ترمینال backend `Ctrl+C`، بعد `npm start`. ۱۰ ثانیه صبر کنید | در ترمینال: «Wellbeing check: 1 alert(s) sent to families» | |
| 2.3 | با `demo.sara` → notification‌ها | «**No news from Zahra Ahmed today**»: «…has not opened ELDERA or said how they feel today. You may want to call…» | |
| 2.4 | backend را دوباره restart کنید | این بار هشدار تکراری **نمی‌آید** (روزی یک بار) | |

> **توجه:** تا وقتی Zahra دوباره وارد اپ نشده یا mood نزده، شرط «خبری نیست» برقرار است. با وارد شدن او همه چیز عادی می‌شود.

## ۳. SOS بدون اینترنت (CR-40)

| # | کار | چه باید ببینید | نتیجه |
|---|---|---|---|
| 3.1 | با `zahra.a` → کارت قرمز SOS | صفحه قرمز «Emergency SOS». بار اول یک پنجره می‌پرسد «Allow ELDERA to send and view SMS messages?» → **Allow** | |
| 3.2 | backend را **خاموش کنید** (در ترمینال `Ctrl+C`). این همان حالت «بدون اینترنت» است | — | |
| 3.3 | دکمه بزرگ SOS را **۳ ثانیه نگه دارید** | صفحه سبز «**Text message sent**»: «There is no internet, so we sent a text message with your location to your emergency contact (0770…)»، دکمه قرمز «Call my emergency contact»، «Try again with internet»، «Back to home» | |
| 3.4 | (اختیاری) اپ Messages روی emulator → پیام‌های ارسال‌شده | پیام «EMERGENCY (ELDERA): Zahra Ahmed needs help now. Place: … Map: https://maps.google.com/?q=… Please call or go there.» | |
| 3.5 | backend را دوباره روشن کنید (`npm start`) → در اپ **Try again with internet** | صفحه عادی «SOS Alert Sent!» با فهرست کسانی که خبر شدند. بعد **Cancel Alert** → «Yes, I am safe» تا هشدار امتحانی لغو شود | |
| 3.6 | (اختیاری) در Settings گوشی اجازه SMS را بردارید و دوباره 3.2 و 3.3 را تکرار کنید | به‌جای ارسال خودکار، اپ Messages با متن آماده باز می‌شود و در ELDERA صفحه «Press Send» می‌آید | |

## ۴. فشار خون و قند خون (CR-41)

| # | کار | چه باید ببینید | نتیجه |
|---|---|---|---|
| 4.1 | با `zahra.a` → روی داشبورد ردیف جدید **My Health** | زیرش نوشته «BP 128/82 · Sugar 165» (آخرین اندازه‌ها) | |
| 4.2 | روی My Health بزنید | دو کارت Blood pressure و Blood sugar با برچسب Normal، نمودار «Last 30 days» (خط‌چین‌ها = حد مجاز، نقطه قرمز = خارج از حد)، و فهرست اندازه‌ها. با دکمه‌های Blood pressure و Blood sugar بالای نمودار، نمودار عوض می‌شود | |
| 4.3 | Blood pressure → **Add** → عدد بالا `85`، عدد پایین `90` → Save | خطا: «The top number must be bigger» (ذخیره نمی‌شود) | |
| 4.4 | عدد بالا `150`، عدد پایین `95` → Save | پیام «Saved. This reading is high; your family has been told.» و کارت بالا قرمز «High» می‌شود | |
| 4.5 | Blood sugar → Add → `110`، «Before eating» → Save | «Saved. This reading is in the normal range.» | |
| 4.6 | دکمه بلندگو کنار «Tap Add after you measure…» | آخرین اندازه‌ها بلند خوانده می‌شود | |
| 4.7 | Log Out → `demo.sara` → notification‌ها | «Zahra Ahmed's blood pressure is high»: «…was 150/95 mmHg, which is higher than normal.» با زدن روی آن، صفحه Zahra باز می‌شود | |
| 4.8 | در صفحه Zahra کارت **Health readings** | «Blood pressure: 150/95 mmHg» با برچسب قرمز High. نوار **Health** در کارت Wellbeing حالا امتیاز دارد | |
| 4.9 | روی کارت Health readings بزنید → یک قند خون اضافه کنید | صفحه «Health of Zahra»: خانواده هم می‌تواند اندازه اضافه کند. در فهرست نوشته «by Sara Ahmed» | |
| 4.10 | (اختیاری) با `demo.nasreen` → My Schedule → یک درخواست فعال Zahra | دکمه «Health of Zahra» کنار «Medicines of Zahra» است (فقط برای درخواست‌های Caregiver confirmed یا In progress) | |

---

بعد از اینکه همه را تست کردید، نتیجه را بگویید. اگر چیزی را خواستید عوض شود، اول آن را درست می‌کنیم، **بعد** اسکرین‌شات‌ها را می‌گیریم تا دوباره‌کاری نشود.
