# راهنمای تست دستی Sprint 3 (SOS، دارو و یادآور، چت، اعلان‌ها)

> **نتیجه‌ی اجرا: ۲۰ Nov 2026 — همه‌ی 38 تست دستی Pass** (تست دستی توسط دانشجو روی Android Emulator، API 37؛ FCM روشن) + تست‌های خودکار بخش ۵.
> مشاهدات حین ساخت و تست که منجر به بهبود شد (CR-30):
> 1. ساعت‌های گذشته‌ی دارویی که همون روز اضافه شده بود «Now» نشون داده می‌شد ← حالا «Earlier».
> 2. صفحه‌ی یادآور بعد از «missed» باز می‌موند ← حالا با Taken / Snooze / Missed خودش بسته می‌شه و یادآور دوم صفحه رو تازه می‌کنه.
> 3. FCM با نسخه‌ی جدید firebase-admin راه نمی‌افتاد و تنظیمش در فایل اشتباه بود ← اصلاح شد و با اپ کاملاً بسته تست شد.

این راهنما رو قدم‌به‌قدم انجام بده. ستون **نتیجه** رو خودت پر کن (Pass / Fail + توضیح)، یا فقط به من بگو
کدوم قدم مشکل داشت. اسکرین‌شات‌ها رو **بعد از** تست می‌گیریم.

---

## ۰. آماده‌سازی

| # | کار | چطور |
|---|---|---|
| 0.1 | Docker Desktop روشن (**Engine running**) | — |
| 0.2 | بک‌اند روشن | تب **ELDERA backend** تو پنل Terminal؛ باید این دو خط رو ببینی: `database: connected` و `Socket.IO on the same port; FCM push: on` |
| 0.3 | داده‌های نمونه (قبلاً انجام شده) | پوشه‌ی `backend` → `npm run seed:demo` → علاوه بر ۶ مراقب، **Sara Ahmed** (دختر Zahra) هم ساخته می‌شه |
| 0.4 | موقعیت Emulator روی سلیمانیه | Extended controls (⋯) → **Location** → `35.5617` و `45.4329` → **Set Location** |
| 0.5 | آخرین نسخه‌ی اپ | Android Studio → ▶ **Run 'app'** |
| 0.6 | اگه اپ پرسید «Allow ELDERA to send you notifications?» | **Allow** |

**حساب‌ها:**

| نقش | username | رمز |
|---|---|---|
| سالمند | `zahra.a` | `NewZahra123` |
| خانواده (دختر Zahra) | `demo.sara` | `Care1234` |
| مراقب | `demo.nasreen` (و بقیه‌ی `demo.*`) | `Care1234` |

> **برای تست سریع یادآور دارو:** فاصله‌ی یادآورها تو اپ واقعی ۱۵ دقیقه‌ست. برای اینکه مجبور نباشی ۳۰ دقیقه صبر کنی،
> تو فایل `android/local.properties` خط `REMINDER_REPEAT_MINUTES=1` گذاشتم (فقط روی کامپیوتر خودت، commit نمی‌شه).
> یعنی موقع تست «۱۵ دقیقه» = **۱ دقیقه** بود. بعد از تست پاک شد و اپ دوباره روی ۱۵ دقیقه‌ست.

> **FCM روشنه** (پروژه‌ی Firebase به اسم ELDERA، ۲۰ Nov 2026): اعلان‌ها حتی وقتی اپ کاملاً بسته‌ست هم می‌رسن.

---

## ۱. SOS اضطراری (UC003)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 1.1 | با `zahra.a` وارد شو → کارت قرمز **Emergency Alert** | پنجره‌ی «Do you need help?» با عکس آمبولانس؛ سؤال بلند خونده می‌شه | ✅ Pass |
| 1.2 | **No** | پنجره بسته می‌شه؛ هیچ هشداری فرستاده نمی‌شه | ✅ Pass |
| 1.3 | دوباره کارت SOS → **Yes, send help** | «Help is on the way» + «We told 7 people…»؛ فهرست: **Sara Ahmed (Family)** و مراقب‌های نزدیک (Caregiver nearby)؛ جمله بلند خونده می‌شه | ✅ Pass |
| 1.4 | ← برگرد به داشبورد | بنر قرمز «Your emergency alert is on» بالای صفحه | ✅ Pass |
| 1.5 | دوباره کارت SOS رو بزن | همون هشدار قبلی نشون داده می‌شه (هشدار دوم ساخته نمی‌شه) | ✅ Pass |
| 1.6 | Log Out → با `demo.sara` وارد شو | بنر قرمز «**Zahra Ahmed needs help!**» + عدد روی زنگوله | ✅ Pass |
| 1.7 | بنر رو بزن | آدرس، تلفن، Medical notes، Emergency contact + دکمه‌های **Call Zahra**، **Open the map**، **Mark as handled** | ✅ Pass |
| 1.8 | **Call Zahra** | صفحه‌ی شماره‌گیر گوشی با شماره‌ی Zahra باز می‌شه (زنگ نزن، برگرد) | ✅ Pass |
| 1.9 | **Mark as handled** → **Yes, handled** | «Marked as handled. Thank you!» و «Handled by Sara Ahmed» | ✅ Pass |
| 1.10 | Log Out → `zahra.a` → زنگوله | «Emergency handled: Sara Ahmed marked Zahra Ahmed's emergency as handled.»؛ بنر قرمز دیگه نیست | ✅ Pass |
| 1.11 | SOS → **Yes, send help** → **I am safe – cancel the alert** → **Yes, I am safe** | «Your alert was cancelled» | ✅ Pass |
| 1.12 | Log Out → `demo.sara` → زنگوله | «Alert cancelled: Zahra Ahmed cancelled the emergency alert and is safe.» | ✅ Pass |

## ۲. دارو و یادآور (UC023، UC004)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 2.1 | `zahra.a` → کاشی **Medication** | «No medicines yet» + دکمه‌ی **Add a medicine** | ✅ Pass |
| 2.2 | **Add a medicine** → بدون پر کردن چیزی **Save** | پیام‌های قرمز زیر اسم، مقدار و «When?» | ✅ Pass |
| 2.3 | اسم `Metformin`، مقدار `1 tablet`، طرز مصرف `With food` (می‌تونی با 🎤 بگی) → عکس **Morning** و **Night** رو بزن | دور دو عکس سبز می‌شه با تیک؛ ساعتش بلند خونده می‌شه | ✅ Pass |
| 2.4 | **Other time** → ساعتِ **۲ دقیقه بعد** رو انتخاب کن → **OK** → **Save** | صفحه‌ی **My Medicines**: بخش **Today** با سه ساعت به ترتیب + کارت دارو با عکس خورشید/ماه | ✅ Pass |
| 2.5 | تو صفحه بمون تا اون ساعت برسه | اعلان «**Time for Metformin**» با دکمه‌های **Taken** و **Snooze 1 min** | ✅ Pass |
| 2.6 | **Taken** | اعلان می‌ره؛ کنار اون ساعت تو Today: ✅ **Taken** | ✅ Pass |
| 2.7 | **Change** → **Other time** → **۲ دقیقه بعد** → **Save** → دکمه‌ی پاور Emulator رو بزن (صفحه قفل بشه) | سر ساعت، **صفحه‌ی بزرگ یادآور روی صفحه‌ی قفل** باز می‌شه و دارو بلند خونده می‌شه | ✅ Pass |
| 2.8 | هیچ دکمه‌ای نزن، ۲ دقیقه صبر کن | بعد از ۱ دقیقه یادآور دوم («Reminder»)؛ بعد از ۱ دقیقه‌ی دیگه صفحه بسته می‌شه | ✅ Pass |
| 2.9 | قفل رو باز کن → Medication | کنار اون ساعت: ❌ **Missed** | ✅ Pass |
| 2.10 | Log Out → `demo.sara` → زنگوله | «**Missed medicine**: Zahra Ahmed did not confirm taking Metformin (1 tablet) at …» | ✅ Pass |
| 2.11 | `zahra.a` → Medication → **Remove** → **Remove** | «Metformin was removed»؛ دیگه یادآوری نمی‌شه | ✅ Pass |

## ۳. چت (UC011)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 3.1 | `zahra.a` → کاشی **Chat** | فهرست: **Sara Ahmed** («Family (Daughter)») و **Nasreen Kareem** («Your caregiver») | ✅ Pass |
| 3.2 | **Sara Ahmed** رو باز کن | «Say hello to Sara!» + دکمه‌های آماده (I am fine، Please call me، Thank you، Yes، No) | ✅ Pass |
| 3.3 | **I am fine** رو بزن | پیام سبز سمت راست با ساعت | ✅ Pass |
| 3.4 | میکروفون 🎤 → جمله‌ای بگو → دکمه‌ی ارسال ➤ | متن گفته‌شده فرستاده می‌شه | ✅ Pass |
| 3.5 | Log Out → `demo.sara` → زنگوله و کاشی **Chat** | Zahra بالای فهرست با عدد پیام‌های نخونده | ✅ Pass |
| 3.6 | Zahra رو باز کن → بنویس `I will come at 5` → ➤ | پیام فرستاده می‌شه | ✅ Pass |
| 3.7 | Log Out → `zahra.a` → Chat → Sara | پیام Sara سمت چپ + دکمه‌ی بلندگو کنارش → بزن، بلند خونده می‌شه؛ زیر پیام آخر خودت «Seen» | ✅ Pass |
| 3.8 | (اعلان زنده) با `zahra.a` روی داشبورد بمون؛ تو VS Code فایل `backend/api-tests/sprint3.http` → درخواست‌های **1**، **2** و **14** رو Send کن | بالای صفحه‌ی گوشی اعلان «**Sara Ahmed**: Hi Mum, did you take your medicine?» | ✅ Pass |
| 3.9 | روی اون اعلان بزن | مستقیم صفحه‌ی چت با Sara باز می‌شه | ✅ Pass |

## ۴. اعلان‌ها (UC017)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 4.1 | روی هر داشبوردی | عدد قرمز روی زنگوله = تعداد اعلان‌های نخونده | ✅ Pass |
| 4.2 | زنگوله رو بزن، بعد برگرد | عدد صفر می‌شه (همه خونده شدن) | ✅ Pass |
| 4.3 | تو فهرست اعلان‌ها روی یه اعلان SOS یا چت بزن | صفحه‌ی مربوطش باز می‌شه | ✅ Pass |

| 4.4 | با `demo.nasreen` وارد شو → دکمه‌ی Home گوشی → اپ رو از لیست برنامه‌های اخیر (دکمه‌ی مربع) **بکش بیرون** تا کاملاً بسته بشه | — | ✅ Pass |
| 4.5 | تو VS Code فایل `backend/api-tests/sprint3.http` → درخواست **1** و بعد **3** (SOS) رو Send کن | با اینکه اپ بسته‌ست، اعلان قرمز «**Emergency: Zahra Ahmed needs help**» میاد (FCM) | ✅ Pass |
| 4.6 | (تمیزکاری) با `zahra.a` وارد شو → بنر قرمز → **I am safe – cancel the alert** | — | ✅ Pass |

## ۵. تست‌های خودکار

| # | دستور | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 5.1 | پوشه‌ی `backend` → `npm test` | `Tests: 203 passed` | ✅ Pass (اجرا شده توسط Claude) |
| 5.2 | پوشه‌ی `android` → `.\gradlew.bat testDebugUnitTest` | `BUILD SUCCESSFUL` (۷۴ تست) | ✅ Pass (اجرا شده توسط Claude) |

> این‌ها با تست خودکار بررسی شدن، چون با یک Emulator تست دستی‌شون سخته: یادآور دوم و «missed» بعد از ۱۵ دقیقه‌ی واقعی،
> ارسال تکراری یک دوز (taken همیشه برنده‌ست)، قانون‌های CR-09 برای چت مراقب ↔ خانواده، مراقب نزدیک‌تر از ۱۰ km
> و مراقب در حال کار برای SOS، و تحویل زنده‌ی پیام با Socket.IO بین دو گوشی.
