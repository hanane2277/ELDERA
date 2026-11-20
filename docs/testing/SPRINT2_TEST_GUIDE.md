# راهنمای تست دستی Sprint 2 (درخواست خدمت، پیشنهاد مراقب، پذیرش/رد، لغو، پیشرفت کار، امتیازدهی)

> **نتیجه‌ی اجرا: ۲۰ Nov 2026 — همه‌ی 44 تست دستی Pass** (تست دستی توسط دانشجو روی Android Emulator، API 37) + تست‌های خودکار بخش ۸.
> مشاهدات حین تست که منجر به بهبود شد (CR-29):
> 1. برای حساب مراقب، دکمه‌ی بلندگو روی کاشی‌ها لازم نبود ← حذف شد.
> 2. انتخاب **Today** با ساعتی که گذشته بود پیام گیج‌کننده می‌داد ← ساعت‌های گذشته غیرفعال شدن و گزینه‌ی «In 1 hour» اضافه شد.
> 3. پیشنهاد دانشجو برای کاربران بی‌سواد ← راهنمای صوتی هر سؤال + میکروفون روی فیلدهای متنی + خوندن خلاصه‌ی درخواست قبل از ارسال.
> 4. صدا بعد از خروج از صفحه ادامه پیدا می‌کرد ← با هر تغییر صفحه و رفتن اپ به پس‌زمینه قطع می‌شه.
> 5. تایپ با صدا روی Emulator چیزی نمی‌نوشت (میکروفون کامپیوتر به Emulator وصل نبود) ← راهنمای وصل کردن میکروفون + پیغام «I did not hear anything».

این راهنما رو قدم‌به‌قدم انجام بده. ستون **نتیجه** رو خودت پر کن (Pass / Fail + توضیح). این جدول بعداً برای
STD (ستون Actual Result و Pass/Fail) و فصل ۵ استفاده می‌شه. اسکرین‌شات‌ها رو **بعد از** تست می‌گیریم.

---

## ۰. آماده‌سازی

| # | کار | چطور |
|---|---|---|
| 0.1 | Docker Desktop روشن باشه (**Engine running**) | — |
| 0.2 | بک‌اند روشن باشه | تب **ELDERA backend** تو پنل Terminal کنار گفتگو؛ باید `database: connected` نوشته باشه. اگه خاموش بود: پوشه‌ی `backend` → `npm start` |
| 0.3 | مراقب‌های نمونه (یک بار؛ قبلاً انجام شده) | پوشه‌ی `backend` → `npm run seed:demo` → ۶ مراقب نمونه دور سلیمانیه ساخته می‌شه |
| 0.4 | موقعیت Emulator روی سلیمانیه باشه | پنجره‌ی Emulator → دکمه‌ی **⋯** (Extended controls) → **Location** → Latitude `35.5617` و Longitude `45.4329` → **Set Location** |
| 0.5 | آخرین نسخه‌ی اپ روی Emulator | Android Studio → ▶ **Run 'app'** |

**حساب‌ها برای تست:**

| نقش | username | رمز |
|---|---|---|
| سالمند | `zahra.a` | `NewZahra123` |
| مراقب‌های نمونه | `demo.shilan`، `demo.nasreen`، `demo.dara`، `demo.hawre`، `demo.bahar`، `demo.kosrat` | `Care1234` |
| مراقب بدون موقعیت | `ali.care` | `Care1234` |

> وقتی اپ اولین بار برای «موقعیت» اجازه خواست، **While using the app** رو بزن.

---

## ۱. درخواست خدمت + پیشنهاد هوشمند (UC005، UC007)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 1.1 | با `zahra.a` وارد شو → کاشی **Request Service** | فرم با ۴ کاشی عکس‌دار (جارو، گوشی پزشکی، سبد خرید، ماشین) | ✅ Pass |
| 1.2 | بدون انتخاب چیزی، پایین برو و **Find a caregiver** رو بزن | صفحه به بالا می‌ره؛ بنر قرمز و پیام زیر «What do you need?» و «When?» | ✅ Pass |
| 1.3 | روی بلندگوی کاشی **Home cleaning** بزن | «Home cleaning» خونده می‌شه | ✅ Pass |
| 1.4 | **Home cleaning** → **Tomorrow** → **Morning 9:00** → **1 hour** | کاشی سبز و تیک‌دار می‌شه؛ دکمه‌های انتخاب‌شده پررنگ می‌شن | ✅ Pass |
| 1.5 | قسمت **4. Where?** رو ببین | آدرس از پروفایل پر شده؛ «Your current location will be used» | ✅ Pass |
| 1.6 | **Find a caregiver** | صفحه‌ی «Finding the best caregiver for you…» و بعد فهرست **Recommended caregivers** | ✅ Pass |
| 1.7 | فهرست رو بررسی کن | ۵ مراقب به ترتیب امتیاز: **Shilan (88)، Nasreen (82)، Dara (72)، Hawre (51)** و یکی دیگه؛ کارت اول «Best match»؛ هر کارت فاصله، امتیاز ستاره‌ای و سال تجربه داره | ✅ Pass |
| 1.8 | **Choose Shilan** → **Send request** | صفحه‌ی **Request details**: «Waiting for caregiver» و «Sent to the caregiver. Waiting for their answer.» | ✅ Pass |

## ۲. رد درخواست و فرستادن خودکار به مراقب بعدی (UC009 AF1، CR-02)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 2.1 | Log Out → با `demo.shilan` وارد شو → **New Requests** | کارت «Home cleaning»، «For Zahra Ahmed»، «0.7 km away»، «Waiting for your answer» | ✅ Pass |
| 2.2 | کارت رو باز کن | جزئیات + فاصله + «Please answer by» (۳۰ دقیقه بعد) + دکمه‌های **Accept** و **Decline** | ✅ Pass |
| 2.3 | **Decline** → **Decline** | به فهرست برمی‌گرده؛ فهرست خالیه | ✅ Pass |
| 2.4 | Log Out → با `zahra.a` وارد شو → زنگوله‌ی **Notifications** | پیغام «Request forwarded»: «Shilan Rauf is not available, so we sent your request to **Nasreen Kareem**.» | ✅ Pass |

## ۳. پذیرش درخواست (UC009)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 3.1 | Log Out → با `demo.nasreen` وارد شو → **New Requests** → کارت رو باز کن → **Accept** → **Accept** | بنر سبز «You accepted the request…»؛ وضعیت «Caregiver confirmed»؛ **شماره‌ی تلفن Zahra** دیده می‌شه | ✅ Pass |
| 3.2 | Log Out → `zahra.a` → **My Requests** | کارت «Home cleaning» با «Caregiver: Nasreen Kareem» و وضعیت «Caregiver confirmed» | ✅ Pass |
| 3.3 | کارت رو باز کن | «Nasreen Kareem will come at the chosen time.» + **شماره‌ی تلفن Nasreen** | ✅ Pass |

## ۴. شروع و پایان کار (UC021) و امتیازدهی (UC022)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 4.1 | تو صفحه‌ی جزئیات Zahra، دکمه‌ی **Cancel request** رو ببین (نزن) | هنوز هست (تا قبل از شروع کار قابل لغوه) | ✅ Pass |
| 4.2 | Log Out → `demo.nasreen` → **My Schedule** → کارت → **Start service** → **Start** | «Service started»؛ وضعیت «In progress» | ✅ Pass |
| 4.3 | **Complete service** → **Complete** | «Service completed. Thank you!»؛ وضعیت «Completed» | ✅ Pass |
| 4.4 | Log Out → `zahra.a` → **My Requests** → کارت → دکمه‌ی **Cancel request** | دیگه نیست (کار تموم شده) | ✅ Pass |
| 4.5 | **Rate the caregiver** → ۵ ستاره → کامنت `Very kind and careful` → **Send rating** | «Thank you for your rating»؛ ردیف «Your rating ★★★★★ “Very kind and careful”»؛ دکمه‌ی امتیاز دیگه نیست | ✅ Pass |
| 4.6 | Log Out → `demo.nasreen` → زنگوله | «New rating: Zahra Ahmed rated your service 5 out of 5.» | ✅ Pass |

## ۵. درخواست همراهی و لغو (UC006، UC013)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 5.1 | `zahra.a` → کاشی **Companionship** | ۴ کاشی عکس‌دار (پیاده‌روی، چای، کتاب، شطرنج) + «Something else» | ✅ Pass |
| 5.2 | **Something else** → بنویس `Go to the market` → **Tomorrow** → **Afternoon 3:00** → **2 hours** → **Find a caregiver** | فهرست Top-5 | ✅ Pass |
| 5.3 | یکی رو انتخاب کن → **Send request** → تو صفحه‌ی جزئیات **Cancel request** → **Cancel request** | «Your request was cancelled»؛ وضعیت «Cancelled» | ✅ Pass |
| 5.4 | Log Out → با همون مراقب وارد شو → زنگوله | «Request cancelled: Zahra Ahmed cancelled the companionship (Go to the market) request.»؛ تو **New Requests** دیگه نیست | ✅ Pass |

## ۶. وقتی هیچ مراقبی نیست (UC007 AF1)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 6.1 | Extended controls → Location → `36.1912` و `44.0092` (اربیل، ۱۴۰ km دورتر) → **Set Location** | — | ✅ Pass |
| 6.2 | `zahra.a` → **Request Service** → **4. Where?** → **Update** → بقیه رو پر کن → **Find a caregiver** | تصویر ساعت شنی + «No caregivers are available near you at that time…» + **Search again** و **Cancel this request** | ✅ Pass |
| 6.3 | **Cancel this request** → **Cancel request** | به صفحه‌ی جزئیات می‌ره با وضعیت «Cancelled» | ✅ Pass |
| 6.4 | موقعیت رو برگردون به `35.5617` و `45.4329` | — | ✅ Pass |

## ۷. در دسترس بودن مراقب (CR-04)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 7.1 | Log Out → `ali.care` → کاشی **Availability** | «You are not available» و کلید خاموش | ✅ Pass |
| 7.2 | کلید رو روشن کن (اگه اجازه‌ی موقعیت خواست، **While using the app**) | بنر سبز «You are available…»؛ کلید روشن | ✅ Pass |
| 7.3 | برگرد به داشبورد | کارت بالا: «Yes / Available» | ✅ Pass |
| 7.4 | Log Out → `zahra.a` → درخواست جدید | Ali هم تو فهرست Top-5 هست (فاصله‌ی ۰ km) | ✅ Pass |
| 7.5 | (تمیزکاری) اون درخواست رو لغو کن؛ با `ali.care` کلید رو خاموش کن | «You are not available» | ✅ Pass |

## ۷.۵ راهنمای صوتی و تایپ با صدا (CR-29)

| # | قدم | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| V.1 | `zahra.a` → **Request Service** (صدای کامپیوتر روشن) | اپ خودش سؤال اول رو می‌خونه: «What do you need? Tap a picture…» | ✅ Pass |
| V.2 | بلندگوی کنار **2. When?** و **3. For how long?** | هر سؤال با گزینه‌هاش خونده می‌شه | ✅ Pass |
| V.3 | میکروفون 🎤 داخل فیلد **Notes for the caregiver** → جمله‌ای بگو، مثلاً «please bring gloves» | صفحه‌ی گوگل «Speak now» باز می‌شه؛ بعد از حرف زدن متن تو فیلد نوشته می‌شه | ✅ Pass |
| V.4 | فرم رو کامل کن → **Find a caregiver** | پنجره‌ی «Is this right?» با عکس و خلاصه‌ی درخواست؛ خلاصه بلند خونده می‌شه | ✅ Pass |
| V.5 | **Change** | پنجره بسته می‌شه، فرم دست‌نخورده می‌مونه | ✅ Pass |
| V.6 | دوباره **Find a caregiver** → **Yes, send** | فهرست مراقب‌ها | ✅ Pass |
| V.7 | روی **Listen** زیر کارت اول | «Best match. Shilan Rauf. 0.7 kilometres away…» | ✅ Pass |
| V.1b | **Request Service** رو باز کن و وسط خوندن سؤال، دکمه‌ی ← بالای صفحه (یا Back گوشی) رو بزن | صدا **فوراً قطع می‌شه** | ✅ Pass |
| V.8 | با یه حساب مراقب وارد شو | کاشی‌های داشبورد مراقب دیگه دکمه‌ی بلندگو ندارن | ✅ Pass |
| V.9 | میکروفون رو بزن و هیچی نگو تا پنجره‌ی گوگل بسته بشه | پیغام «Sorry, I did not hear anything. Check the microphone and try again.» | ✅ Pass |

> برای V.3 روی Emulator: پنجره‌ی Emulator → **⋯** → **Microphone** → گزینه‌ی **Virtual microphone uses host audio input** رو روشن کن تا میکروفون کامپیوتر به Emulator وصل بشه.
> این گزینه با هر بار خاموش/روشن شدن Emulator **دوباره خاموش می‌شه**؛ اگه گوگل گفت «Didn't catch that»، اول همین رو چک کن.
> میکروفون ویندوز هم باید اجازه داشته باشه: Settings → Privacy & security → Microphone → **Let desktop apps access your microphone** روشن باشه.

## ۸. تست‌های خودکار

| # | دستور | نتیجه‌ی مورد انتظار | نتیجه |
|---|---|---|---|
| 8.1 | پوشه‌ی `backend` → `npm test` | `Tests: 169 passed` | ✅ Pass (اجرا شده توسط Claude) |
| 8.2 | پوشه‌ی `android` → `.\gradlew.bat testDebugUnitTest` | `BUILD SUCCESSFUL` (۶۱ تست) | ✅ Pass (اجرا شده توسط Claude) |

> **فرستادن خودکار بعد از ۳۰ دقیقه بی‌جواب** (CR-02) با تست خودکار بررسی شده (`30-minute timeout -> offer expires and goes to the next caregiver`)، چون صبر کردن ۳۰ دقیقه‌ای تو تست دستی عملی نیست.
