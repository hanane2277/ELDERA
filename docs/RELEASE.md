# ساخت APK نهایی (Release)

## نسخه‌ی فعلی
- **فایل:** `dist/ELDERA-1.0.4.apk`
- **نسخه:** `versionName 1.0.4`، `versionCode 14` (CR-43 تا CR-45)
- **سرور:** سرور آنلاین `https://api-production-9d0c289e.up.railway.app`. فقط APK را بفرستید و نصب کنید؛ با هر اینترنتی کار می‌کند و لپ‌تاپ لازم نیست.
- **به‌روز کردن سرور آنلاین بعد از تغییر backend:** در پوشه `backend` بزنید `railway up --service api`.
- **امضا:** امضاشده با کلید Release پروژه (`CN=ELDERA, OU=FYP, O=QIU, C=IQ`)

## کلید امضا — خیلی مهم
- **فایل‌های کلید:** `android/keystore/eldera-release.jks` و رمزش تو `android/keystore.properties`. هر دو **بیرون از Git** هستن (`.gitignore`).
- **پشتیبان:** از این دو فایل یه نسخه‌ی پشتیبان جای امن نگه دار، مثلاً فلش یا Google Drive شخصی خودت.
- **چرا مهمه:** همه‌ی نسخه‌های بعدی باید با **همین کلید** امضا بشن تا روی نسخه‌ی قبلی نصب بشن. اگه کلید گم بشه، نسخه‌ی جدید فقط بعد از پاک کردن اپ قبلی نصب می‌شه و داده‌ی روی گوشی از بین می‌ره.
- **به هیچ‌کس نده.**

## ساخت نسخه‌ی جدید بعد از تغییر اپ
1. **بالا بردن شماره‌ی نسخه:** تو `android/app/build.gradle.kts`، `versionCode` رو یکی بیشتر کن (۱۰ → ۱۱). اگه خواستی `versionName` رو هم عوض کن (مثلاً `1.0.1`).
2. **ساخت:** پوشه‌ی `android` →
   ```
   .\gradlew.bat assembleRelease
   ```
3. **خروجی:** فایل ساخته‌شده تو `android/app/build/outputs/apk/release/app-release.apk` قرار می‌گیره. اسمش رو عوض کن (مثلاً `ELDERA-1.0.1.apk`) و بذارش تو `dist/`.
4. **نصب روی Emulator / گوشی:**
   ```
   adb install -r dist\ELDERA-1.0.1.apk
   ```
   `-r` یعنی روی نسخه‌ی قبلی نصب کن؛ داده‌ها می‌مونن.

## نصب روی گوشی بدون کابل (CR-42)
1. فایل `dist/ELDERA-1.0.1.apk` را با تلگرام برای خودتان بفرستید، روی گوشی بازش کنید و **Install** بزنید.
   - اگر گوشی اجازه نداد: «Install unknown apps» را برای تلگرام روشن کنید.
   - اگر Play Protect هشدار داد: **Install anyway**. دلیلش این است که اپ از Play Store نیامده.
2. لپ‌تاپ و گوشی باید روی **یک Wi-Fi** باشند (یا لپ‌تاپ به hotspot همان گوشی وصل باشد). Docker و backend
   (`npm start`) روی لپ‌تاپ روشن باشند.
3. در صفحه Login **روی کلمه «ELDERA» بالای صفحه انگشت را نگه دارید** (long press) تا پنجره Server باز شود.
   - آدرس Wi-Fi لپ‌تاپ را بنویسید. اگر عوض شده باشد، با دستور `ipconfig` روی لپ‌تاپ پیدا کنید (خط IPv4 Address زیر Wi-Fi).
   - **Test connection** بزنید. اگر «Connected» آمد، **Save** بزنید. اپ یک بار بسته و باز می‌شود.
4. اگر Test connection وصل نشد، احتمالاً Windows Firewall جلوی پورت ۳۰۰۰ را گرفته. یک بار در **PowerShell با Run as administrator** بزنید:
   ```powershell
   New-NetFirewallRule -DisplayName "ELDERA server (port 3000)" -Direction Inbound -Protocol TCP -LocalPort 3000 -Action Allow -Profile Private,Public
   ```

## وصل شدن به سرور
- **روی گوشی:** صفحه Login → long press روی «ELDERA» (CR-45). آدرس روی خود گوشی ذخیره می‌شود و برای Wi-Fi جدید APK جدید لازم نیست.
- **ساخت APK با آدرس دیگر:** `.\gradlew.bat assembleRelease -PapiBaseUrl=http://192.168.1.20:3000/api/`
- **Emulator:** آدرس پیش‌فرض نسخه debug همان `127.0.0.1` است و `adb reverse` خودکار انجام می‌شود.
- **امنیت:** سرور نمایشی روی لپ‌تاپ HTTPS ندارد، برای همین نسخه Release اتصال HTTP را قبول می‌کند. اگر سرور روی اینترنت (cloud) برود، باید HTTPS شود و این اجازه برداشته شود.

## نکته
APK فقط یه خروجی از کده. هر تغییری بعداً بدی، با مراحل بالا نسخه‌ی جدید ساخته می‌شه و روی قبلی نصب می‌شه.
