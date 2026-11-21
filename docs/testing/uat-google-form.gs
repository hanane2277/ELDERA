// Builds the ELDERA UAT Google Form (Google Apps Script). Run createElderaUatForm once; the log shows the links.
function createElderaUatForm() {
  var form = FormApp.create('ELDERA – User Acceptance Test');
  form.setDescription('Thank you for testing ELDERA. First install the app (the APK you received), then do the tasks for your role, ' +
    'then answer the questions. It takes about 20–30 minutes. No names are collected.\n\n' +
    'For every task choose:  S = I did it without help,  H = I needed a small hint,  F = I could not do it.');
  form.setCollectEmail(false);

  form.addTextItem().setTitle('Participant code (e.g. P1, P2 …)').setRequired(true);
  var role = form.addMultipleChoiceItem().setTitle('Your role in the test').setRequired(true);
  form.addMultipleChoiceItem().setTitle('Age range').setRequired(true)
    .setChoiceValues(['Under 30', '30–44', '45–59', '60–69', '70 or older']);
  form.addTextItem().setTitle('Phone model (e.g. Samsung A54)');

  var cols = ['S – without help', 'H – with a hint', 'F – could not do it'];
  function tasks(title, rows) {
    var page = form.addPageBreakItem().setTitle(title);
    form.addGridItem().setTitle('Tasks').setRows(rows).setColumns(cols).setRequired(true);
    form.addParagraphTextItem().setTitle('Was any task difficult or confusing? Which one and why?');
    return page;
  }

  var elderly = tasks('Tasks – Elderly user', [
    'E1 Create an account as an elderly user and log in',
    'E2 Tell the app how you feel today',
    'E3 Ask for help to clean your home tomorrow morning for 1 hour and choose a caregiver',
    'E4 Add the medicine "Vitamin D, 1 capsule" for this evening',
    'E5 Record your blood pressure 125 over 80 (My Health)',
    'E6 Accept your family member\'s request to follow your care (My Family)',
    'E7 Send a message to your family member (Chat)',
    'E8 Send an emergency alert (hold the SOS button), then cancel it because you are safe',
    'E9 Use a speaker button to hear what "Medication" does',
    'R1 After the caregiver finishes, rate the caregiver with stars']);
  var family = tasks('Tasks – Family member', [
    'F1 Create an account as a family member',
    'F2 Link your account to your elderly relative (their username or phone)',
    'F3 Open your relative\'s page: how do they feel today, did they take their medicines?',
    'F4 Find the Wellbeing score and say why it is that number',
    'F5 When the emergency alert arrives, open it and find where your relative is',
    'F6 Reply to your relative\'s message',
    'R1 After a service is completed, rate the caregiver with stars']);
  var caregiver = tasks('Tasks – Caregiver', [
    'C1 Create a caregiver account and, after approval, turn on your availability',
    'C2 Accept the new request from the elderly user',
    'C3 Start the service, then mark it as completed',
    'C4 Look at the medicines of the person you care for']);

  var q = form.addPageBreakItem().setTitle('Questions about the app')
    .setHelpText('1 = strongly disagree … 5 = strongly agree');
  var sus = ['I think that I would like to use this app frequently.',
    'I found the app unnecessarily complex.',
    'I thought the app was easy to use.',
    'I think that I would need the support of a technical person to be able to use this app.',
    'I found the various functions in this app were well integrated.',
    'I thought there was too much inconsistency in this app.',
    'I would imagine that most people would learn to use this app very quickly.',
    'I found the app very cumbersome to use.',
    'I felt very confident using the app.',
    'I needed to learn a lot of things before I could get going with this app.'];
  form.addGridItem().setTitle('Part A – Usability (SUS)')
    .setRows(sus.map(function (t, i) { return 'SUS' + (i + 1) + ' ' + t; }))
    .setColumns(['1', '2', '3', '4', '5']).setRequired(true);
  form.addGridItem().setTitle('Part B – ELDERA')
    .setRows(['B1 The text and buttons were large and clear enough for me.',
      'B2 The pictures, icons and the speaker button helped me understand what to do.',
      'B3 I would feel safer (or my relative would be safer) with the emergency button and the family alerts.',
      'B4 (family members) The wellbeing score and its reasons were easy to understand.'])
    .setColumns(['1', '2', '3', '4', '5']);
  form.addParagraphTextItem().setTitle('What did you like most?');
  form.addParagraphTextItem().setTitle('What was difficult or confusing?');
  form.addParagraphTextItem().setTitle('What is missing?');

  // Each role goes to its own task page, then to the questions.
  role.setChoices([role.createChoice('Elderly user', elderly), role.createChoice('Family member', family),
    role.createChoice('Caregiver', caregiver)]);
  // In Forms the jump after a section is set on the page break that follows it.
  family.setGoToPage(q);     // after elderly tasks -> questions
  caregiver.setGoToPage(q);  // after family tasks -> questions
  q.setGoToPage(FormApp.PageNavigationType.CONTINUE);

  var sheet = SpreadsheetApp.create('ELDERA – UAT responses');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());
  Logger.log('Share with participants: ' + form.getPublishedUrl());
  Logger.log('Edit the form: ' + form.getEditUrl());
  Logger.log('Responses sheet: ' + sheet.getUrl());
}
