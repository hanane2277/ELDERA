/**
 * ELDERA – User Acceptance Testing form (Google Apps Script).
 * How to use: script.google.com → New project → paste this file → choose createElderaUatForm → Run → allow access.
 * The log (View → Logs / Execution log) shows two links: one to EDIT the form, one to SEND to participants.
 * Answers are collected in a Google Sheet created next to the form.
 */
function createElderaUatForm() {
  const form = FormApp.create('ELDERA – User Acceptance Test');
  form.setDescription(
    'Thank you for testing ELDERA, a care app for elderly people and their families.\n' +
    '1) Install the ELDERA app from the file you received.\n' +
    '2) Choose your role below and try each task on your own phone, without help if you can.\n' +
    '3) Answer the short questions at the end. It takes about 20–30 minutes. No names are needed.');
  form.setProgressBar(true);
  form.setCollectEmail(false);

  const DONE = ['Done by myself', 'Done with a little help', 'Could not do it'];

  // ---- about you
  const role = form.addMultipleChoiceItem().setTitle('Which role are you testing?').setRequired(true);
  form.addMultipleChoiceItem().setTitle('Your age').setChoiceValues(['Under 30', '30–44', '45–59', '60–69', '70 or older']).setRequired(true);
  form.addTextItem().setTitle('Your phone model (e.g. Samsung A15)');

  function taskPage(title, intro, tasks) {
    const page = form.addPageBreakItem().setTitle(title).setHelpText(intro);
    tasks.forEach(function (t, i) {
      form.addMultipleChoiceItem().setTitle((i + 1) + '. ' + t[0]).setHelpText('You have finished when: ' + t[1])
        .setChoiceValues(DONE).setRequired(true);
    });
    form.addParagraphTextItem().setTitle('Was any task difficult or confusing? Which one, and what happened?');
    return page;
  }

  const elderly = taskPage('Tasks – Elderly user',
    'A family member may sit with you and write the answers, but please do the tasks yourself.', [
      ['Create an account as an "Elderly User" and log in.', 'you see your name on the main screen'],
      ['Tell the app how you feel today.', 'you chose Good, Okay or Not well and see "Thank you"'],
      ['Ask for someone to help you clean your home tomorrow morning for one hour, and choose a caregiver.', 'the request says "Waiting for caregiver"'],
      ['Add your medicine "Vitamin D, 1 capsule" for this evening.', 'the medicine is in your list with the time'],
      ['Record your blood pressure 125 over 80.', 'the reading shows "Normal"'],
      ['Accept your family member\'s request to follow your care (if someone sent one).', 'your relative is shown in "My Family"'],
      ['Send a message to your family member or caregiver.', 'your message is shown in the chat'],
      ['Pretend you need help: send an emergency alert, then cancel it because you are safe.', 'you see "Your alert was cancelled"'],
      ['Tap a speaker button to hear what a button does.', 'the phone reads it aloud'],
      ['After a service is completed, rate the caregiver with stars (skip if no service was completed).', 'you see "Thank you for your rating"'],
    ]);

  const family = taskPage('Tasks – Family member', 'You follow an elderly relative. Your relative (or the tester) must accept your link.', [
    ['Create an account as a "Family Member".', 'you see the family main screen'],
    ['Link your account to your elderly relative (use their username or phone number).', 'it says "Waiting for their answer"'],
    ['After they accept: open their page. How do they feel today, and did they take their medicines?', 'you can tell their mood and "Medicines today"'],
    ['Find the "Wellbeing" score. Why is it that number?', 'you can name at least one reason'],
    ['When your relative sends an emergency alert, open it and find where they are.', 'you see the alert with the address'],
    ['Send a message to your relative.', 'your message is shown in the chat'],
  ]);

  const caregiver = taskPage('Tasks – Caregiver', 'After you register, the project owner approves your caregiver account.', [
    ['Create an account as a "Caregiver". After approval, turn on your availability.', 'it says "You are available"'],
    ['Accept a new request from an elderly user.', 'the request says "Caregiver confirmed"'],
    ['Start the service, then mark it as completed.', 'the request says "Completed"'],
    ['Look at the medicines of the person you care for.', 'you see their medicine list'],
  ]);

  // ---- questionnaire
  const sus = form.addPageBreakItem().setTitle('Your opinion').setHelpText('1 = strongly disagree, 5 = strongly agree.');
  form.addGridItem().setTitle('About the app (System Usability Scale)').setRequired(true)
    .setRows([
      '1. I think that I would like to use this app frequently.',
      '2. I found the app unnecessarily complex.',
      '3. I thought the app was easy to use.',
      '4. I think that I would need the support of a technical person to be able to use this app.',
      '5. I found the various functions in this app were well integrated.',
      '6. I thought there was too much inconsistency in this app.',
      '7. I would imagine that most people would learn to use this app very quickly.',
      '8. I found the app very cumbersome to use.',
      '9. I felt very confident using the app.',
      '10. I needed to learn a lot of things before I could get going with this app.',
    ])
    .setColumns(['1', '2', '3', '4', '5']);
  form.addGridItem().setTitle('About ELDERA').setRequired(true)
    .setRows([
      '11. The text and buttons were large and clear enough for me.',
      '12. The pictures, icons and speaker buttons helped me understand what to do.',
      '13. I (or my relative) would feel safer with the emergency button and the family alerts.',
      '14. The wellbeing score and its reasons were easy to understand (family members; others choose 3).',
    ])
    .setColumns(['1', '2', '3', '4', '5']);
  form.addParagraphTextItem().setTitle('What did you like most?');
  form.addParagraphTextItem().setTitle('What was difficult or confusing?');
  form.addParagraphTextItem().setTitle('What is missing, or what would you change?');

  // ---- routing: each role goes to its own tasks, then to the questionnaire
  role.setChoices([
    role.createChoice('Elderly user (60+)', elderly),
    role.createChoice('Family member', family),
    role.createChoice('Caregiver', caregiver),
  ]);
  // A page break's "go to" is where the page BEFORE it goes when finished:
  // the elderly page (before "Family") and the family page (before "Caregiver") both jump to the questionnaire;
  // the caregiver page is followed by the questionnaire anyway.
  family.setGoToPage(sus);
  caregiver.setGoToPage(sus);

  const sheet = SpreadsheetApp.create('ELDERA – UAT answers');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log('EDIT the form:      ' + form.getEditUrl());
  Logger.log('SEND to participants: ' + form.getPublishedUrl());
  Logger.log('Answers sheet:      ' + sheet.getUrl());
}
