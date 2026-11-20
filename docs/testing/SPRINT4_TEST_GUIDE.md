# راهنمای تست دستی Sprint 4 (وصل شدن خانواده، داشبورد پایش، پایش درخواست‌ها توسط ادمین)

این راهنما رو قدم‌به‌قدم انجام بده و هر جا مشکلی بود بگو. اسکرین‌شات‌ها رو **بعد از** تست می‌گیریم.

---

## ۰. آماده‌سازی

| # | کار | چطور |
|---|---|---|
| 0.1 | Docker و بک‌اند روشن | تب **ELDERA backend** تو پنل Terminal؛ `database: connected` و `FCM push: on` |
| 0.2 | آخرین نسخه‌ی اپ | Android Studio → ▶ **Run 'app'** |
| 0.3 | یه حساب خانواده‌ی جدید | تو اپ: **Create an account** → **Family Member** → مثلاً اسم `Karim Ahmed`، username `karim.a`، رمز دلخواه → **Create Account** |

**حساب‌ها:** سالمند `zahra.a` / `NewZahra123`، خانواده‌ی از قبل وصل `demo.sara` / `Care1234`، خانواده‌ی جدید `karim.a` (رمز خودت)، ادمین (همون حساب Sprint 1).

---

## ۱. درخواست وصل شدن (UC018)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 1.1 | با `karim.a` وارد شو | کارت «No elderly relative linked yet» با دکمه‌ی **Link now** | |
| 1.2 | **Link now** (یا کاشی **Link Elderly**) → بدون پر کردن چیزی **Send request** | پیام قرمز زیر فیلد و زیر «You are their…» | |
| 1.3 | فیلد رو `nobody.here` بنویس، **Son** رو بزن → **Send request** | «No elderly user was found with that email, phone number or username» | |
| 1.4 | فیلد رو `zahra.a` کن → **Send request** | بنر سبز «Request sent to Zahra Ahmed…»؛ کارت Zahra با «Waiting for their answer» | |
| 1.5 | دوباره `zahra.a` + **Son** → **Send request** | «Your request is already waiting for Zahra Ahmed's answer» | |
| 1.6 | برگرد به داشبورد | کارت «Waiting for Zahra Ahmed to accept» | |

## ۲. جواب سالمند (UC024)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 2.1 | Log Out → `zahra.a` → زنگوله | «Family link request: Karim Ahmed (Son) would like to follow your care…» | |
| 2.2 | روی همون اعلان بزن (یا کاشی جدید **My Family**) | کارت زرد «Karim Ahmed – Your son would like to follow your care» + **Yes, accept** و **No, decline**؛ جمله بلند خونده می‌شه | |
| 2.3 | **No, decline** | «Request declined»؛ کارت می‌ره | |
| 2.4 | Log Out → `karim.a` → زنگوله | «Link declined: Zahra Ahmed declined your request…»؛ تو **Link Elderly** کارت «Declined» | |
| 2.5 | دوباره درخواست بده (`zahra.a` + **Son**) → Log Out → `zahra.a` → **My Family** → **Yes, accept** | «Karim Ahmed can now follow your care»؛ Karim زیر «My family» با **Call**، **Message**، **Remove** | |
| 2.6 | Log Out → `karim.a` | کارت **Zahra Ahmed** «Tap to see today's care, medicines and alerts» | |

## ۳. داشبورد پایش خانواده (UC008)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 3.1 | با `demo.sara` وارد شو → کارت **Zahra Ahmed** (یا کاشی **Monitoring**) | اسم و آدرس، **Call** و **Message**، کارت‌های «Medicines today» و «Next care visit»، فهرست «Last 14 days» | |
| 3.2 | روی یه به‌روزرسانی SOS بزن | صفحه‌ی Emergency alert اون هشدار | |
| 3.3 | برگرد → روی «Next care visit» بزن | جزئیات درخواست **بدون** هیچ دکمه‌ای (فقط دیدن) | |
| 3.4 | برگرد → «Medicines today» | صفحه‌ی **Medicines of Zahra Ahmed** با Today و «Last 7 days» | |
| 3.5 | با `karim.a` (تازه وصل شده) داشبورد Zahra رو باز کن | همون اطلاعات Zahra دیده می‌شه | |
| 3.6 | (پاک کردن) `zahra.a` → **My Family** → کنار Karim **Remove** → **Remove** | Karim از فهرست می‌ره و بهش خبر داده می‌شه؛ با `karim.a` دیگه کارت Zahra نیست | |

## ۴. پایش درخواست‌ها توسط ادمین (UC020)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 4.1 | با حساب ادمین وارد شو → تب سوم **Requests** | همه‌ی درخواست‌ها با شماره، نوع، اسم سالمند/مراقب، زمان و وضعیت؛ کنار هر وضعیت تعدادش | |
| 4.2 | **Caregiver confirmed** رو بزن | فقط درخواست‌های همون وضعیت؛ دوباره بزنی همه برمی‌گردن | |
| 4.3 | **Companionship** رو بزن | فقط درخواست‌های همراهی | |
| 4.4 | تو جستجو بنویس `Nasreen` | فقط درخواست‌هایی که Nasreen مراقبشونه | |
| 4.5 | روی یه درخواست بزن | جزئیات **بدون** دکمه (فقط دیدن) | |

## ۵. تست‌های خودکار

| # | دستور | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 5.1 | پوشه‌ی `backend` → `npm test` | `Tests: 217 passed` | ✅ Pass (اجرا شده توسط Claude) |
| 5.2 | پوشه‌ی `android` → `.\gradlew.bat testDebugUnitTest` | `BUILD SUCCESSFUL` (۸۰ تست) | ✅ Pass (اجرا شده توسط Claude) |
