# راهنمای تست دستی Sprint 1 (Auth، Profile، Manage Users، Approve Caregiver)

> **نتیجه‌ی اجرا: ۱۹ Nov 2026 — همه‌ی ۴۸ تست Pass** (تست دستی توسط دانشجو روی Android Emulator، API 37).
> مشاهدات حین تست که منجر به بهبود شد (CR-19):
> 1. بعد از خطای اعتبارسنجی، بنر خطا بالای فرم دیده نمی‌شد ← فرم حالا خودکار به بالا اسکرول می‌کند.
> 2. در تست 3.7 یک فاصله‌ی پنهان در «Confirm new password» پیام گیج‌کننده‌ی «Passwords do not match» می‌داد ← حالا پیام دقیق «Remove the extra space at the start or end» نمایش داده می‌شود و پسوردی که با فاصله شروع/تمام شود پذیرفته نمی‌شود.

این راهنما رو قدم‌به‌قدم انجام بده. ستون **نتیجه** رو خودت پر کن (Pass / Fail + توضیح). این جدول بعداً برای
STD (ستون Actual Result و Pass/Fail) و فصل ۵ استفاده می‌شه. اسکرین‌شات‌ها رو **بعد از** اینکه همه‌چیز رو تست کردی
با `docs/SCREENSHOTS.md` می‌گیریم.

---

## ۰. آماده‌سازی (یک بار)

| # | کار | دستور / جای کلیک |
|---|---|---|
| 0.1 | Docker Desktop رو باز کن و صبر کن پایینش بنویسه **Engine running** | — |
| 0.2 | دیتابیس رو **از صفر** بساز (اکانت‌های تستی قبلی پاک می‌شن، فقط Admin می‌مونه) | Git Bash: `cd /c/Users/GPC/Projects/ELDERA` بعد `docker compose down -v && docker compose up -d` |
| 0.3 | بک‌اند رو روشن کن و این ترمینال رو **باز نگه دار** | `cd backend` بعد `npm run dev` → باید ببینی `database: connected` |
| 0.4 | Android Studio → **Open** → پوشه‌ی `C:\Users\GPC\Projects\ELDERA\android` → صبر کن Gradle Sync تموم بشه | — |
| 0.5 | Emulator رو روشن کن | Device Manager (سمت راست) → ▶ کنار `Medium Phone API 37` |
| 0.6 | دکمه‌ی سبز **Run ▶** رو بزن | اپ نصب و باز می‌شه |

نکته‌ها:
- **اولین بار باز شدن اپ** روی emulator ممکنه ۱۵–۲۰ ثانیه طول بکشه (مخصوصاً وقتی Google Play داره خودش رو آپدیت می‌کنه). بعدش سریع‌تر می‌شه.
- می‌تونی با **کیبورد خود کامپیوتر** توی emulator تایپ کنی.
- اکانت Admin: ایمیل و پسوردش بالای فایل `database/init/02_seed_admin.sql` نوشته شده.
- اگه هر جا صفحه‌ی سفید دیدی و بعد از ۳۰ ثانیه درست نشد، اپ رو ببند و دوباره باز کن و **به من بگو** (یه بار موقع تست من این اتفاق افتاد، بعد از نصب مجدد).

---

## ۱. ثبت‌نام (UC001)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 1.1 | روی **Create an account** بزن | صفحه‌ی «Who are you?» با سه کارت بزرگ || ✅ Pass |
| 1.2 | **Elderly User** رو انتخاب کن، بدون پر کردن چیزی **Create Account** رو بزن | بنر قرمز «Please correct the highlighted fields» و پیام قرمز زیر Name، Email، Phone، Password || ✅ Pass |
| 1.3 | داده‌ی غلط وارد کن: Name = `M`، Email = `margaret`، Phone = `abc`، Password = `123`، Confirm = `456` → Create Account | زیر هر فیلد پیام مخصوص خودش (حداقل ۲ کاراکتر، ایمیل نامعتبر، ۷ تا ۱۵ رقم، حداقل ۸ کاراکتر، Passwords do not match) || ✅ Pass |
| 1.4 | دکمه‌ی **Show** کنار پسورد رو بزن | پسورد قابل دیدن می‌شه، دکمه می‌شه Hide || ✅ Pass |
| 1.5 | داده‌ی درست: Name `Margaret Wilson`، Email `margaret@email.com`، Phone `0123456789`، Address `123 Main Street`، Medical notes `Diabetes`، Emergency contact `John Wilson` / `0123000000`، Password و Confirm = `Test@1234` → Create Account | برمی‌گرده به صفحه‌ی **Login** با بنر سبز «Account created successfully. Please log in.» || ✅ Pass |
| 1.6 | دوباره با **همون ایمیل** ثبت‌نام کن (نقش Family) | پیام «An account with this email already exists» زیر Email || ✅ Pass |
| 1.7 | یه **Caregiver** ثبت کن: `Sarah Johnson` / `sarah@email.com` / `0123456700` / Experience `8` / Specialization `Elderly care` / Password `Care@1234` | قبل از فرم بنر «Caregiver accounts are reviewed by an administrator» دیده می‌شه؛ بعد از ثبت، بنر سبز روی Login || ✅ Pass |
| 1.8 | یه Caregiver دیگه: `Lisa Anderson` / `lisa@email.com` / `0123456711` / Experience `5` / `Nursing` / `Care@1234` | مثل 1.7 || ✅ Pass |
| 1.9 | یه **Family Member**: `John Wilson` / `john@email.com` / `0123456722` / `Family@1234` | فرمش فیلدهای پزشکی/تجربه نداره؛ ثبت موفق || ✅ Pass |

## ۲. ورود و خروج (UC002)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 2.1 | Login خالی → Log In | «Email is required» و «Password is required» || ✅ Pass |
| 2.2 | `margaret@email.com` با پسورد `WrongPass123` | بنر قرمز «Invalid email or password»، پسورد پاک می‌شه || ✅ Pass |
| 2.3 | ایمیلی که وجود نداره، مثلاً `nobody@email.com` | **همون** پیام 2.2 (برای امنیت فرقی نمی‌ذاره) || ✅ Pass |
| 2.4 | `margaret@email.com` / `Test@1234` | داشبورد سالمند: «Good morning/afternoon/evening, Margaret»، کارت قرمز SOS، ۶ کاشی || ✅ Pass |
| 2.5 | روی کارت SOS یا Request Service بزن | دیالوگ «This feature is coming in the next version» || ✅ Pass |
| 2.6 | اپ رو کامل ببند (دکمه‌ی مربع → swipe up) و دوباره باز کن | بدون Login مستقیم به داشبورد Margaret می‌ره (session ۷ روزه) || ✅ Pass |
| 2.7 | آیکون پروفایل (بالا راست) → **Log Out** → Cancel | چیزی عوض نمی‌شه || ✅ Pass |
| 2.8 | دوباره Log Out → **Log out** | صفحه‌ی Login با بنر سبز «You have been logged out.» || ✅ Pass |
| 2.9 | دکمه‌ی Back گوشی رو بزن | به داشبورد برنمی‌گرده (اپ بسته می‌شه) || ✅ Pass |

## ۳. پروفایل (UC014)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 3.1 | با Margaret وارد شو → آیکون پروفایل | اطلاعات کامل: ایمیل، تلفن، آدرس، Medical notes، Emergency contact، Member since || ✅ Pass |
| 3.2 | **Edit Profile** | فرم پر شده با اطلاعات فعلی؛ ایمیل قابل تغییر نیست (متن توضیح بالای فرم) || ✅ Pass |
| 3.3 | Phone رو کن `+964 770 111 2222`، Medical notes رو کن `Diabetes, high blood pressure` → Save | برمی‌گرده به پروفایل و اطلاعات جدید دیده می‌شه (تلفن بدون فاصله ذخیره می‌شه) || ✅ Pass |
| 3.4 | Edit Profile → Name رو خالی کن → Save | پیام «Name is required»، ذخیره نمی‌شه || ✅ Pass |
| 3.5 | **Change Password** → Current `Wrong1234`، New/Confirm `Test@5678` | «Current password is incorrect» || ✅ Pass |
| 3.6 | Current `Test@1234`، New `short1` | پیام حداقل ۸ کاراکتر || ✅ Pass |
| 3.7 | Current `Test@1234`، New و Confirm `Test@5678` | بنر سبز «Password changed successfully» || ✅ Pass |
| 3.8 | Log Out و با پسورد **قدیمی** وارد شو، بعد با **جدید** | قدیمی: Invalid؛ جدید: وارد می‌شه || ✅ Pass |

## ۴. Caregiver قبل از تأیید

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 4.1 | با `sarah@email.com` / `Care@1234` وارد شو | صفحه‌ی زرد «Waiting for approval» با دکمه‌های Check again، View notifications، Log out || ✅ Pass |
| 4.2 | **Check again** | هنوز همون صفحه (چون Admin تأیید نکرده) || ✅ Pass |
| 4.3 | Log out | برمی‌گرده به Login || ✅ Pass |

## ۵. پنل Admin (UC010، UC019)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 5.1 | با اکانت Admin وارد شو | «Administrator Panel» با دو تب Users و **Pending (2)** || ✅ Pass |
| 5.2 | تب Users → فیلتر **Caregiver** | فقط Sarah و Lisa با برچسب «Pending approval» || ✅ Pass |
| 5.3 | فیلتر All → توی Search بنویس `wil` | Margaret Wilson و John Wilson || ✅ Pass |
| 5.4 | تب **Pending** → روی Sarah **Approve** | بنر سبز «Sarah Johnson has been approved»، از لیست حذف می‌شه، عنوان می‌شه Pending (1) || ✅ Pass |
| 5.5 | روی Lisa **Reject** → دلیل بنویس `Missing nursing certificate` → Reject | بنر «Lisa Anderson has been rejected» || ✅ Pass |
| 5.6 | تب Users → روی **Margaret** بزن | صفحه‌ی User Details با همه‌ی اطلاعات + دکمه‌های Edit User و Deactivate Account || ✅ Pass |
| 5.7 | **Edit User** → آدرس رو عوض کن (Admin ایمیل رو هم می‌تونه عوض کنه) → Save | User Details با اطلاعات جدید || ✅ Pass |
| 5.8 | روی **System Administrator** بزن | پیام «Administrator accounts cannot be changed here»، دکمه‌ای نیست || ✅ Pass |
| 5.9 | روی **John Wilson** → Deactivate Account → Deactivate | بنر «Account deactivated»، برچسب قرمز Deactivated، دکمه می‌شه Activate Account || ✅ Pass |

## ۶. نتیجه‌ی تصمیم‌های Admin از دید کاربرها

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 6.1 | Admin رو Log Out کن، با `john@email.com` / `Family@1234` وارد شو | بنر قرمز «Your account has been deactivated. Please contact the administrator.» || ✅ Pass |
| 6.2 | با `sarah@email.com` وارد شو | این بار **داشبورد Caregiver** (Rating: New، Experience: 8 yrs، کاشی‌ها) || ✅ Pass |
| 6.3 | آیکون زنگوله (Notifications) | نوتیفیکیشن «Account approved» || ✅ Pass |
| 6.4 | با `lisa@email.com` وارد شو | صفحه‌ی قرمز «Application not approved» → View notifications → دلیل «Missing nursing certificate» دیده می‌شه || ✅ Pass |
| 6.5 | با Admin وارد شو → John → **Activate Account**؛ بعد با John وارد شو | John وارد داشبورد Family می‌شه (کارت «No elderly relative linked yet») || ✅ Pass |

## ۷. حالت‌های خطا

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 7.1 | ترمینال بک‌اند رو با Ctrl+C خاموش کن، توی اپ Log In بزن | بعد از چند ثانیه: «Cannot reach the ELDERA server. Please check your internet connection…» (اپ کرش نمی‌کنه) || ✅ Pass |
| 7.2 | بک‌اند رو دوباره روشن کن (`npm run dev`) و Log In | کار می‌کنه || ✅ Pass |

## ۸. تست‌های خودکار (برای اطمینان و اسکرین‌شات)

| # | دستور | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 8.1 | `bash database/tests/run_db_tests.sh` (از پوشه‌ی ELDERA) | `30 passed, 0 failed` || ✅ Pass (اجرا شده توسط دانشجو و Claude) |
| 8.2 | `cd backend && npm test` | `Tests: 78 passed` || ✅ Pass (اجرا شده توسط دانشجو و Claude) |
| 8.3 | `cd android && ./gradlew testDebugUnitTest` | `BUILD SUCCESSFUL` (۲۹ تست) || ✅ Pass (اجرا شده توسط دانشجو و Claude) |


## ۹. ورود با شماره / username، Forgot Password و فیلدهای اجباری (CR-25، CR-26، CR-27) — ۱۹ نوامبر ۲۰۲۶

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 9.1 | صفحه‌ی Login رو باز کن | فیلد «Email, phone or username» و لینک «Forgot your password?» دیده می‌شه || ✅ Pass |
| 9.2 | Profile حساب Margaret | ردیف Username = `margaret28` (از migration) || ✅ Pass |
| 9.3 | Create an account → Elderly → فرم خالی → Create Account | خطای «… is required» زیر همه‌ی فیلدها به‌جز Emergency contact name || ✅ Pass |
| 9.4 | ثبت‌نام Zahra (`zahra.a`، `07701112222`، Medical notes = None، بدون نام تماس اضطراری) | به Login برمی‌گرده؛ در دیتابیس ذخیره شده و emergency contact name خالیه || ✅ Pass |
| 9.5 | ورود با username `zahra.a` | داشبورد Zahra || ✅ Pass |
| 9.6 | ورود با شماره `07701112222` | داشبورد Zahra || ✅ Pass |
| 9.7 | Forgot your password? → `zahra.a` → Send Code | پیغام سبز؛ کد ۶ رقمی در ترمینال بک‌اند چاپ می‌شه || ✅ Pass |
| 9.8 | «Send a new one» → کد جدید + رمز `NewZahra123` → Change Password | برگشت به Login با «Your password has been changed» || ✅ Pass |
| 9.9 | ورود با `zahra.a` و رمز جدید | داشبورد Zahra || ✅ Pass |

تست‌های خودکار بعد از این تغییرات: دیتابیس ۳۴، بک‌اند ۱۱۶، اندروید ۴۵ — همه Pass.

---

وقتی تموم شد، هر چیزی که Fail شد یا عجیب بود رو بهم بگو تا درستش کنم؛ بعد می‌ریم سراغ اسکرین‌شات‌ها یکی‌یکی.
