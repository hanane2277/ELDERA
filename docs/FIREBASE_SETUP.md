# روشن کردن FCM (Firebase Cloud Messaging) — CR-11

اپ و بک‌اند **بدون Firebase هم کامل کار می‌کنن**: تا وقتی اپ بازه (یا تازه بسته شده)، همه‌ی اعلان‌ها از طریق
Socket.IO می‌رسن و گوشی خودش نوتیفیکیشن نشون می‌ده؛ یادآور دارو هم محلیه و اصلاً به اینترنت نیاز نداره.
FCM فقط این رو اضافه می‌کنه که **وقتی اپ کاملاً بسته‌ست** هم اعلان (مثلاً SOS) برسه.

حدود ۱۰ دقیقه طول می‌کشه و رایگانه. با حساب گوگل خودت انجام بده.

## ۱. ساخت پروژه
1. برو به https://console.firebase.google.com → **Create a project**
2. اسم: `ELDERA` → Google Analytics لازم نیست (خاموش) → **Create project**

## ۲. فایل اپ اندروید (`google-services.json`)
1. تو صفحه‌ی پروژه، آیکون اندروید (**Add app → Android**)
2. **Android package name**: `com.eldera.app` (دقیقاً همین) → **Register app**
3. **Download google-services.json** → فایل رو بذار اینجا: `android/app/google-services.json`
4. بقیه‌ی مراحل اون صفحه (اضافه کردن SDK) لازم نیست، قبلاً انجام شده → **Next** … **Continue to console**

## ۳. کلید بک‌اند (service account)
1. چرخ‌دنده‌ی بالا-چپ → **Project settings** → تب **Service accounts**
2. **Generate new private key** → **Generate key** → یه فایل JSON دانلود می‌شه
3. اسمش رو بذار `firebase-service-account.json` و بذارش تو پوشه‌ی `backend`
4. تو فایل `.env` (پوشه‌ی اصلی پروژه) این خط رو اضافه کن:
   ```
   FCM_SERVICE_ACCOUNT=backend/firebase-service-account.json
   ```

> هر دو فایل تو `.gitignore` هستن و **commit نمی‌شن** (کلید خصوصیه؛ به هیچ‌کس نده).

## ۴. اجرا
1. بک‌اند رو دوباره راه بنداز (`npm start`) → باید بنویسه `FCM push: on`
2. Android Studio → ▶ **Run 'app'** (با وجود `google-services.json`، Firebase خودکار فعال می‌شه)
3. با یه حساب وارد شو؛ اپ توکن گوشی رو خودش به سرور می‌ده (`POST /api/users/me/devices`)

## ۵. تست
1. با `demo.nasreen` وارد شو، بعد اپ رو **کامل ببند** (از لیست برنامه‌های اخیر بکش بیرون)
2. از یه گوشی/حساب دیگه (یا REST Client) با `zahra.a` دکمه‌ی SOS رو بزن
3. روی گوشیِ Nasreen باید اعلان قرمز «Emergency: Zahra Ahmed needs help» بیاد، با اینکه اپ بسته‌ست
