// فرم فارسی UAT برای ELDERA (Google Apps Script). تابع createElderaUatFormFa را یک بار اجرا کنید؛ لینک‌ها در Execution log می‌آید.
// The task codes (E1, F1, C1, R1, SUS1, B1) are kept so the answers can be analysed together with the English form.
function createElderaUatFormFa() {
  var form = FormApp.create('ELDERA – تست پذیرش کاربر (UAT)');
  form.setDescription('از اینکه ELDERA را امتحان می‌کنید سپاسگزاریم. اول اپ را نصب کنید (فایل APK که برایتان فرستاده شده)، بعد کارهای ' +
    'مربوط به نقش خودتان را انجام دهید و در آخر به سؤال‌ها جواب بدهید. حدود ۲۰ تا ۳۰ دقیقه طول می‌کشد. اسم شما پرسیده نمی‌شود.\n\n' +
    'زبان اپ انگلیسی است؛ اسم دکمه‌ها و صفحه‌ها در کارها به انگلیسی نوشته شده تا همان را در اپ پیدا کنید.\n\n' +
    'برای هر کار انتخاب کنید:  S = بدون کمک انجام دادم،  H = با کمی راهنمایی انجام دادم،  F = نتوانستم انجام دهم.');
  form.setCollectEmail(false);

  form.addTextItem().setTitle('کد شرکت‌کننده (مثلاً P1، P2 …)').setRequired(true);
  var role = form.addMultipleChoiceItem().setTitle('نقش شما در این تست').setRequired(true);
  form.addMultipleChoiceItem().setTitle('گروه سنی').setRequired(true)
    .setChoiceValues(['زیر ۳۰ سال', '۳۰ تا ۴۴', '۴۵ تا ۵۹', '۶۰ تا ۶۹', '۷۰ سال یا بیشتر']);
  form.addTextItem().setTitle('مدل گوشی (مثلاً Samsung A54)');

  var cols = ['S – بدون کمک', 'H – با کمی راهنمایی', 'F – نتوانستم'];
  function tasks(title, rows) {
    var page = form.addPageBreakItem().setTitle(title);
    form.addGridItem().setTitle('کارها').setRows(rows).setColumns(cols).setRequired(true);
    form.addParagraphTextItem().setTitle('آیا کاری سخت یا گیج‌کننده بود؟ کدام و چرا؟');
    return page;
  }

  var elderly = tasks('کارها – سالمند', [
    'E1 به عنوان سالمند (Elderly User) حساب بسازید و وارد شوید',
    'E2 به اپ بگویید امروز حالتان چطور است (How do you feel today?)',
    'E3 برای فردا صبح، یک ساعت کمک برای تمیز کردن خانه بخواهید (Request Service) و یک caregiver انتخاب کنید',
    'E4 داروی «Vitamin D، یک کپسول» را برای امشب اضافه کنید (Medication)',
    'E5 فشار خون ۱۲۵ روی ۸۰ را ثبت کنید (My Health)',
    'E6 درخواست عضو خانواده‌تان را برای دنبال کردن مراقبت‌هایتان قبول کنید (My Family)',
    'E7 به عضو خانواده‌تان پیام بدهید (Chat)',
    'E8 هشدار اضطراری بفرستید (دکمه SOS را نگه دارید)، بعد چون حالتان خوب است آن را لغو کنید (Cancel Alert)',
    'E9 با دکمه بلندگو بشنوید که بخش «Medication» چه کاری می‌کند',
    'R1 بعد از تمام شدن کار caregiver، به او ستاره بدهید (Rate the caregiver)']);
  var family = tasks('کارها – عضو خانواده', [
    'F1 به عنوان عضو خانواده (Family Member) حساب بسازید',
    'F2 حسابتان را به سالمند خانواده‌تان وصل کنید (با username یا شماره تلفن او)',
    'F3 صفحه سالمند خانواده‌تان را باز کنید: امروز حالش چطور است؟ داروهایش را خورده است؟',
    'F4 امتیاز Wellbeing را پیدا کنید و بگویید چرا این عدد است',
    'F5 وقتی هشدار اضطراری (SOS) رسید، آن را باز کنید و ببینید سالمند کجاست',
    'F6 به پیام سالمند خانواده‌تان جواب بدهید',
    'R1 بعد از تمام شدن یک سرویس، به caregiver ستاره بدهید (Rate the caregiver)']);
  var caregiver = tasks('کارها – مراقب (Caregiver)', [
    'C1 به عنوان Caregiver حساب بسازید و بعد از تأیید، در دسترس بودن خود را روشن کنید (Availability)',
    'C2 درخواست جدید سالمند را قبول کنید (New Requests → Accept)',
    'C3 سرویس را شروع کنید (Start Service) و بعد آن را تمام‌شده علامت بزنید (Complete Service)',
    'C4 داروهای فردی را که از او مراقبت می‌کنید ببینید']);

  var q = form.addPageBreakItem().setTitle('سؤال‌هایی درباره اپ')
    .setHelpText('۱ = کاملاً مخالفم … ۵ = کاملاً موافقم');
  var sus = ['فکر می‌کنم دوست دارم از این اپ زیاد استفاده کنم.',
    'به نظرم اپ بی‌دلیل پیچیده بود.',
    'به نظرم استفاده از اپ آسان بود.',
    'فکر می‌کنم برای استفاده از این اپ به کمک یک فرد فنی نیاز دارم.',
    'به نظرم بخش‌های مختلف اپ به خوبی با هم هماهنگ بودند.',
    'به نظرم در اپ ناهماهنگی زیادی وجود داشت.',
    'فکر می‌کنم بیشتر مردم خیلی سریع یاد می‌گیرند با این اپ کار کنند.',
    'استفاده از اپ برایم خیلی دست‌وپاگیر بود.',
    'هنگام استفاده از اپ اعتمادبه‌نفس زیادی داشتم.',
    'قبل از شروع کار با اپ، باید چیزهای زیادی یاد می‌گرفتم.'];
  form.addGridItem().setTitle('بخش الف – سهولت استفاده (SUS)')
    .setRows(sus.map(function (t, i) { return 'SUS' + (i + 1) + ' ' + t; }))
    .setColumns(['1', '2', '3', '4', '5']).setRequired(true);
  form.addGridItem().setTitle('بخش ب – ELDERA')
    .setRows(['B1 نوشته‌ها و دکمه‌ها برای من به اندازه کافی بزرگ و واضح بودند.',
      'B2 تصویرها، آیکون‌ها و دکمه بلندگو به من کمک کردند بفهمم چه کار کنم.',
      'B3 با دکمه اضطراری و هشدارهای خانواده، احساس امنیت بیشتری دارم (یا سالمند خانواده‌ام امن‌تر است).',
      'B4 (فقط عضو خانواده) امتیاز Wellbeing و دلیل‌هایش را راحت فهمیدم.'])
    .setColumns(['1', '2', '3', '4', '5']);
  form.addParagraphTextItem().setTitle('چه چیزی را بیشتر از همه دوست داشتید؟');
  form.addParagraphTextItem().setTitle('چه چیزی سخت یا گیج‌کننده بود؟');
  form.addParagraphTextItem().setTitle('چه چیزی کم است؟');

  // Each role goes to its own task page, then to the questions.
  role.setChoices([role.createChoice('سالمند (Elderly User)', elderly), role.createChoice('عضو خانواده (Family Member)', family),
    role.createChoice('مراقب (Caregiver)', caregiver)]);
  family.setGoToPage(q);     // after elderly tasks -> questions
  caregiver.setGoToPage(q);  // after family tasks -> questions
  q.setGoToPage(FormApp.PageNavigationType.CONTINUE);

  var sheet = SpreadsheetApp.create('ELDERA – UAT responses (فارسی)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());
  Logger.log('Share with participants: ' + form.getPublishedUrl());
  Logger.log('Edit the form: ' + form.getEditUrl());
  Logger.log('Responses sheet: ' + sheet.getUrl());
}
