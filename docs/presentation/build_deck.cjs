// ELDERA FYP2 presentation: FYP1 recap (slides 1-5), live demo roadmap (6), results and closing after the demo (7-9).
//   NODE_PATH=<folder with pptxgenjs, react-icons, react, react-dom, sharp> node build_deck.cjs <out.pptx>
const path = require('path');
const pptxgen = require('pptxgenjs');
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa6');

const ROOT = path.join(__dirname, '..', '..');
const DOCS = path.join(ROOT, 'docs');
const IMG = {
  icon: path.join(DOCS, 'branding', 'eldera_icon_art_window.png'),
  usecase: path.join(DOCS, 'srs', 'diagrams', 'png', 'use_case_diagram.png'),
  arch: path.join(DOCS, 'srs', 'diagrams', 'png', 'sdd_architecture.png'),
  hero: path.join(DOCS, 'readme', 'hero.png'),
};
const OUT = process.argv[2] || 'ELDERA_FYP2_Presentation.pptx';

// Colours of the application's green theme
const THEME = {
  name: 'ELDERA',
  headFontFace: 'Calibri',
  bodyFontFace: 'Calibri',
  colors: {
    dk1: '1E2A12', lt1: 'FFFFFF', dk2: '304711', lt2: 'EEF4E6',
    accent1: '304711', accent2: '8ABF3B', accent3: 'C0392B', accent4: 'E8A33D', accent5: '55604A', accent6: 'DCE9CC',
    hlink: '304711', folHlink: '55604A',
  },
};
const HEX = THEME.colors;

async function icon(name, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: '#' + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return 'image/png;base64,' + buf.toString('base64');
}

(async () => {
  const pres = new pptxgen();
  pres.layout = 'LAYOUT_16x9'; // 10 x 5.625 in
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = 'ELDERA – Smart Elderly Care System using AI (FYP 2)';
  pres.author = 'Hanane Mohsen Molla Mirzaie';
  const C = pres.SchemeColor;

  // ------------------------------------------------------------------ layouts
  pres.defineSlideMaster({
    title: 'ELDERA_DARK', background: { color: HEX.dk2 },
    objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 2.35, w: 8.8, h: 0.9, fontSize: 40, bold: true, color: C.background1, align: 'center', valign: 'middle', margin: 0 }, text: '' } },
              { placeholder: { options: { name: 'body', type: 'body', x: 0.6, y: 3.25, w: 8.8, h: 0.6, fontSize: 18, color: C.accent6, align: 'center', valign: 'top', margin: 0 }, text: '' } }],
  });
  pres.defineSlideMaster({
    title: 'ELDERA_CONTENT', background: { color: C.background1 },
    objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 9.0, h: 0.7, fontSize: 30, bold: true, color: C.text2, align: 'left', valign: 'middle', margin: 0 }, text: '' } },
              { text: { text: 'ELDERA  |  FYP 2', options: { x: 0.5, y: 5.2, w: 4, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } }],
    slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: 'right' },
  });

  const card = (s, x, y, w, h, fill = C.background2) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill } });
  const text = (s, t, o) => s.addText(t, { isTextBox: true, margin: 0, color: C.text1, fontSize: 14, valign: 'top', ...o });
  const circleIcon = async (s, name, x, y, d, bg = C.accent1, fg = 'FFFFFF') => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: bg }, line: { color: bg } });
    s.addImage({ data: await icon(name, fg), x: x + d * 0.25, y: y + d * 0.25, w: d * 0.5, h: d * 0.5 });
  };

  // ------------------------------------------------------------------ 1 title
  pres.addSection({ title: 'FYP 1 recap' });
  let s = pres.addSlide({ masterName: 'ELDERA_DARK', sectionTitle: 'FYP 1 recap' });
  s.addImage({ path: IMG.icon, x: 4.15, y: 0.45, w: 1.7, h: 1.7, rounding: true });
  s.addText('ELDERA', { placeholder: 'title' });
  s.addText('Smart Elderly Care System using AI', { placeholder: 'body' });
  text(s, 'Hanane Mohsen Molla Mirzaie  (QIU231SECJ005)\nSupervisor: Mr. Sasan Sarbast\nFinal Year Project 2  ·  Faculty of Computing, UTM  ·  December 2026',
       { x: 1, y: 4.1, w: 8, h: 1.0, fontSize: 13, color: C.background1, align: 'center', paraSpaceAfter: 2 });
  s.addNotes('Greet the panel. "Good morning. My name is Hanane, and my project is ELDERA, a smart elderly care app, supervised by Mr. Sasan Sarbast. ' +
    'I will start with a short summary of FYP 1, then I will show the finished application live, and at the end the test results."');

  // ------------------------------------------------------------------ 2 problem + survey
  s = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'FYP 1 recap' });
  s.addText('Older adults living alone need more than one app', { placeholder: 'title' });
  const probs = [['FaUserClock', 'More older people live alone', 'Their children often live far away for study or work'],
                 ['FaPills', 'Many daily needs', 'Medicines, emergencies, daily tasks and company'],
                 ['FaLayerGroup', 'Apps cover one need each', 'CareZone, MyTherapy (medicines), Papa (company), Honor (caregivers)']];
  for (let i = 0; i < probs.length; i++) {
    const y = 1.3 + i * 1.2;
    await circleIcon(s, probs[i][0], 0.5, y, 0.6);
    text(s, probs[i][1], { x: 1.3, y: y - 0.02, w: 3.4, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
    text(s, probs[i][2], { x: 1.3, y: y + 0.33, w: 3.4, h: 0.6, fontSize: 13, color: C.accent5 });
  }
  s.addChart(pres.charts.BAR, [{ name: 'Respondents', labels: ['Loneliness', 'Contacting family', 'Finding a caregiver', 'Transportation', 'Managing medicines', 'Emergency response'],
    values: [58.6, 58.6, 62.1, 65.5, 72.4, 79.3] }], {
    x: 5.0, y: 1.15, w: 4.6, h: 3.85, barDir: 'bar', chartColors: [HEX.accent2],
    showTitle: true, title: 'Main daily challenges (survey, % of respondents)', titleFontSize: 12, titleColor: HEX.dk1, titleFontFace: '+mn-lt',
    showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 10, dataLabelColor: HEX.dk1, dataLabelFontFace: '+mn-lt', dataLabelFormatCode: '0.0"%"',
    catAxisLabelColor: HEX.accent5, catAxisLabelFontSize: 10, catAxisLabelFontFace: '+mn-lt', valAxisHidden: true, valAxisMaxVal: 100,
    valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false,
  });
  s.addNotes('FYP 1 recap, problem. "The number of older people is growing, and many live alone. In my survey of 30 respondents, emergency response ' +
    'and managing medicines were the biggest daily challenges. Existing apps each solve only one need, so families use several apps. ' +
    'Of the respondents who had used an elderly care app, 59 percent were not satisfied."');

  // ------------------------------------------------------------------ 3 objectives + scope
  s = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'FYP 1 recap' });
  s.addText('One app, four users, four objectives', { placeholder: 'title' });
  const objs = ['Elicit the requirements from elderly people, families and caregivers',
                'Design the application and its modules (SRS, SDD)',
                'Develop it with Kotlin, Node.js and MySQL, with a rule-based AI caregiver recommendation',
                'Test it: functional testing and user acceptance testing'];
  for (let i = 0; i < objs.length; i++) {
    const y = 1.25 + i * 0.95;
    s.addShape(pres.shapes.OVAL, { x: 0.5, y, w: 0.5, h: 0.5, fill: { color: C.accent2 }, line: { color: C.accent2 } });
    text(s, String(i + 1), { x: 0.5, y, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: C.background1, align: 'center', valign: 'middle' });
    text(s, objs[i], { x: 1.15, y: y - 0.02, w: 3.6, h: 0.8, fontSize: 14, valign: 'middle' });
  }
  const roles = [['FaPersonCane', 'Elderly user', 'Requests help, medicines, SOS, mood, health'],
                 ['FaPeopleRoof', 'Family member', 'Follows a relative, gets alerts, wellbeing'],
                 ['FaUserNurse', 'Caregiver', 'Receives requests, availability, chat'],
                 ['FaUserShield', 'Administrator', 'Approves caregivers, users, requests']];
  for (let i = 0; i < roles.length; i++) {
    const x = 5.1 + (i % 2) * 2.25, y = 1.2 + Math.floor(i / 2) * 1.95;
    card(s, x, y, 2.1, 1.8);
    await circleIcon(s, roles[i][0], x + 0.15, y + 0.15, 0.55);
    text(s, roles[i][1], { x: x + 0.15, y: y + 0.8, w: 1.85, h: 0.32, fontSize: 15, bold: true, color: C.text2 });
    text(s, roles[i][2], { x: x + 0.15, y: y + 1.12, w: 1.85, h: 0.6, fontSize: 11, color: C.accent5 });
  }
  s.addNotes('"The aim was one app for four users: the elderly person, their family, caregivers and an administrator. ' +
    'Objectives one and two were done in FYP 1; objectives three and four, development and testing, are what I did in FYP 2."');

  // ------------------------------------------------------------------ 4 FYP1 design
  s = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'FYP 1 recap' });
  s.addText('FYP 1: Scrum, requirements and design', { placeholder: 'title' });
  card(s, 0.5, 1.2, 2.6, 3.8);
  const facts = [['28', 'use cases with user stories and acceptance criteria (SRS)'], ['3', 'layers: Android app, REST API, MySQL (SDD)'],
                 ['5', 'sprints: Sprint 0 in FYP 1, Sprints 1-4 in FYP 2']];
  for (let i = 0; i < facts.length; i++) {
    const y = 1.4 + i * 1.18;
    text(s, facts[i][0], { x: 0.7, y, w: 2.2, h: 0.55, fontSize: 32, bold: true, color: C.text2 });
    text(s, facts[i][1], { x: 0.7, y: y + 0.55, w: 2.2, h: 0.55, fontSize: 12, color: C.accent5 });
  }
  s.addImage({ path: IMG.usecase, x: 3.3, y: 1.1, w: 2.75, h: 3.85, sizing: { type: 'contain', w: 2.75, h: 3.85 } });
  s.addImage({ path: IMG.arch, x: 6.2, y: 1.7, w: 3.3, h: 2.3, sizing: { type: 'contain', w: 3.3, h: 2.3 } });
  text(s, 'Use case diagram', { x: 3.3, y: 4.95, w: 2.75, h: 0.25, fontSize: 10, italic: true, color: C.accent5, align: 'center' });
  text(s, 'System architecture', { x: 6.2, y: 4.05, w: 3.3, h: 0.25, fontSize: 10, italic: true, color: C.accent5, align: 'center' });
  text(s, 'Full-size diagrams: backup slides at the end', { x: 6.2, y: 4.55, w: 3.3, h: 0.3, fontSize: 10, color: C.accent5, align: 'center' });
  s.addNotes('"I used Scrum. In FYP 1, Sprint 0, I gathered the requirements, wrote the product backlog and designed the system: ' +
    '28 use cases in the SRS and a three-layer architecture in the SDD. In FYP 2 I built it in four sprints. ' +
    'Each sprint ended with a review and a test." (If asked about the diagrams, they are in the SRS and SDD appendices.)');

  // ------------------------------------------------------------------ 5 FYP1 -> FYP2
  s = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'FYP 1 recap' });
  s.addText('FYP 2: built in four sprints, with new features', { placeholder: 'title' });
  const sprints = [['1', 'Accounts', 'Register, login, roles, admin approval'], ['2', 'Care services', 'Requests, AI recommendation, rating'],
                   ['3', 'Safety', 'SOS, medicine reminders, chat'], ['4', 'Monitoring', 'Family dashboard, admin, release']];
  for (let i = 0; i < sprints.length; i++) {
    const x = 0.5 + i * 2.27;
    card(s, x, 1.2, 2.1, 1.55);
    text(s, 'Sprint ' + sprints[i][0], { x: x + 0.15, y: 1.32, w: 1.8, h: 0.3, fontSize: 11, bold: true, color: C.accent2 });
    text(s, sprints[i][1], { x: x + 0.15, y: 1.62, w: 1.8, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
    text(s, sprints[i][2], { x: x + 0.15, y: 2.0, w: 1.8, h: 0.65, fontSize: 11, color: C.accent5 });
  }
  text(s, 'Added beyond the FYP 1 plan', { x: 0.5, y: 3.0, w: 9, h: 0.35, fontSize: 16, bold: true, color: C.text2 });
  const adds = [['FaHeartPulse', 'Wellbeing score with reasons'], ['FaCommentSms', 'SOS by SMS without internet'], ['FaFaceSmile', 'Daily mood check-in'],
                ['FaDroplet', 'Blood pressure and sugar'], ['FaVolumeHigh', 'Read-aloud and voice typing'], ['FaCloud', 'Online server, any phone']];
  for (let i = 0; i < adds.length; i++) {
    const x = 0.5 + (i % 3) * 3.05, y = 3.5 + Math.floor(i / 3) * 0.75;
    await circleIcon(s, adds[i][0], x, y, 0.5, C.accent6, HEX.dk2);
    text(s, adds[i][1], { x: x + 0.62, y, w: 2.35, h: 0.5, fontSize: 13, valign: 'middle' });
  }
  s.addNotes('"In FYP 2 each sprint delivered one part. I also added features that came from testing and feedback: a wellbeing score that ' +
    'explains itself, SOS by text message when there is no internet, a daily mood check-in, blood pressure and sugar readings, ' +
    'read-aloud and voice typing for users who find reading hard, and an online server so the app works on any phone. Now I will show the app."');

  // ------------------------------------------------------------------ 6 demo roadmap
  pres.addSection({ title: 'Live demo' });
  s = pres.addSlide({ masterName: 'ELDERA_DARK', sectionTitle: 'Live demo' });
  text(s, 'Live demonstration', { x: 0.6, y: 0.55, w: 8.8, h: 0.8, fontSize: 36, bold: true, color: C.background1, align: 'center', valign: 'middle' });
  const demo = [['FaPersonCane', 'Elderly', 'Home, request + AI, medicine, health, chat, SOS'], ['FaUserNurse', 'Caregiver', 'Accept, start and complete a request'],
                ['FaPeopleRoof', 'Family', 'SOS alert, dashboard, wellbeing'], ['FaUserShield', 'Admin', 'Approve caregivers, follow requests']];
  for (let i = 0; i < demo.length; i++) {
    const x = 0.5 + i * 2.3;
    card(s, x, 1.75, 2.1, 2.75, '3E5A1A');
    await circleIcon(s, demo[i][0], x + 0.7, 1.95, 0.7, C.accent2, HEX.dk2);
    text(s, (i + 1) + '. ' + demo[i][1], { x: x + 0.1, y: 2.8, w: 1.9, h: 0.4, fontSize: 17, bold: true, color: C.background1, align: 'center' });
    text(s, demo[i][2], { x: x + 0.15, y: 3.25, w: 1.8, h: 1.1, fontSize: 12, color: C.accent6, align: 'center' });
  }
  s.addNotes('Switch to the emulator now. Follow the demo order in the presentation guide: elderly user, caregiver, family member, administrator.');

  // ------------------------------------------------------------------ 7 results
  pres.addSection({ title: 'Results' });
  s = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'Results' });
  s.addText('Testing results: all acceptance criteria met', { placeholder: 'title' });
  const stats = [['83.3%', 'of UAT tasks done without help', '21 real users · target 80%'], ['82.1', 'mean SUS usability score', 'target 68 · "excellent"'],
                 ['88 / 88', 'black-box test cases passed', 'equivalence partitioning + BVA'], ['347', 'automated tests passing', '261 back-end · 86 Android']];
  for (let i = 0; i < stats.length; i++) {
    const x = 0.5 + (i % 2) * 2.35, y = 1.2 + Math.floor(i / 2) * 1.95;
    card(s, x, y, 2.2, 1.8);
    text(s, stats[i][0], { x: x + 0.15, y: y + 0.15, w: 1.9, h: 0.65, fontSize: 30, bold: true, color: C.text2 });
    text(s, stats[i][1], { x: x + 0.15, y: y + 0.82, w: 1.9, h: 0.5, fontSize: 12, bold: true });
    text(s, stats[i][2], { x: x + 0.15, y: y + 1.32, w: 1.9, h: 0.35, fontSize: 10, color: C.accent5 });
  }
  s.addChart(pres.charts.BAR, [{ name: 'Without help', labels: ['Elderly users (7)', 'Family members (8)', 'Caregivers (6)'], values: [87.1, 78.6, 83.3] }], {
    x: 5.4, y: 1.15, w: 4.1, h: 2.4, barDir: 'col', chartColors: [HEX.accent2],
    showTitle: true, title: 'UAT tasks done without help, by group (%)', titleFontSize: 12, titleColor: HEX.dk1, titleFontFace: '+mn-lt',
    showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 10, dataLabelColor: HEX.dk1, dataLabelFontFace: '+mn-lt', dataLabelFormatCode: '0.0',
    catAxisLabelColor: HEX.accent5, catAxisLabelFontSize: 10, catAxisLabelFontFace: '+mn-lt', valAxisHidden: true, valAxisMaxVal: 100, valAxisMinVal: 0,
    valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false,
  });
  card(s, 5.4, 3.75, 4.1, 1.25);
  text(s, 'Performance', { x: 5.55, y: 3.85, w: 3.8, h: 0.3, fontSize: 13, bold: true, color: C.text2 });
  text(s, 'Slowest request 72 ms · SOS delivered in ≤ 108 ms\n50 concurrent users, 1 000 requests, 0 errors · 100% availability',
       { x: 5.55, y: 4.17, w: 3.85, h: 0.75, fontSize: 11, color: C.text1 });
  s.addNotes('"21 real users tested the app: 7 elderly people, 8 family members and 6 caregivers. 83 percent of the tasks were done without help ' +
    'and the usability score was 82, well above the average of 68. All 88 black-box cases passed, and the automated tests run on every change. ' +
    'The non-functional requirements were measured too: response time, SOS delivery, 50 users at once and availability."');

  // ------------------------------------------------------------------ 8 limitations + future
  s = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'Results' });
  s.addText('Limitations and future work', { placeholder: 'title' });
  const cols = [['Limitations', 'FaTriangleExclamation', ['Rule-based AI: weights set by rules, not learned from data', 'Wellbeing score is an early warning, not a medical diagnosis',
                  'Android only; English only', 'No delivery confirmation for the offline SMS', 'UAT: 21 users, two days; no administrator tested']],
                ['Future work', 'FaRocket', ['Compare the rules with machine learning once real data exists', 'Fall detection and readings from health devices',
                  'iOS version; Kurdish and Arabic', 'Video calls with family and caregivers', 'Payment for care services']]];
  for (let i = 0; i < 2; i++) {
    const x = 0.5 + i * 4.6;
    card(s, x, 1.2, 4.4, 3.4, i === 0 ? C.background2 : C.accent6);
    await circleIcon(s, cols[i][1], x + 0.2, 1.35, 0.5);
    text(s, cols[i][0], { x: x + 0.85, y: 1.35, w: 3.3, h: 0.5, fontSize: 18, bold: true, color: C.text2, valign: 'middle' });
    s.addText(cols[i][2].map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < cols[i][2].length - 1 } })),
              { isTextBox: true, x: x + 0.2, y: 2.0, w: 4.0, h: 2.9, fontSize: 13, color: C.text1, paraSpaceAfter: 6, valign: 'top', margin: 0 });
  }
  s.addNotes('"The AI is rule-based and explainable; with enough real data it can be compared with machine learning. The wellbeing score warns ' +
    'the family, it is not a diagnosis. Next steps would be fall detection, connected health devices, iOS and more languages."');

  // ------------------------------------------------------------------ 9 thank you
  s = pres.addSlide({ masterName: 'ELDERA_DARK', sectionTitle: 'Results' });
  s.addImage({ path: IMG.icon, x: 4.25, y: 0.5, w: 1.5, h: 1.5, rounding: true });
  s.addText('Thank you', { placeholder: 'title' });
  s.addText('Questions are welcome', { placeholder: 'body' });
  text(s, 'Code and APK: github.com/hanane2277/ELDERA\nDemo video: youtu.be/p1MThzd4pxo',
       { x: 1, y: 4.15, w: 8, h: 0.8, fontSize: 13, color: C.background1, align: 'center' });
  s.addNotes('Thank the panel and the supervisor, then wait for questions. The Q&A preparation is in the presentation guide.');

  // ------------------------------------------------------------------ backup slides (only if the panel asks)
  pres.addSection({ title: 'Backup' });
  const PNG = path.join(DOCS, 'srs', 'diagrams', 'png');
  const backup = async (title, img, side, notes, imgBox) => {
    const b = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'Backup' });
    b.addText(title, { placeholder: 'title' });
    const [x, y, w, h] = imgBox;
    b.addImage({ path: path.join(PNG, img), x, y, w, h, sizing: { type: 'contain', w, h } });
    if (side) {
      b.addText(side.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < side.length - 1 } })),
                { isTextBox: true, x: 0.5, y: 1.3, w: 4.2, h: 3.7, fontSize: 13, color: C.text1, paraSpaceAfter: 8, valign: 'top', margin: 0 });
    }
    b.addNotes(notes);
    return b;
  };
  await backup('Backup: use case diagram', 'use_case_diagram.png',
    ['28 use cases, 4 actors: elderly user, family member, caregiver, administrator',
     'Shared use cases in the middle: register, login, profile, notifications, messages',
     '<<include>>: Request Service and Request Companionship always run Recommend Caregiver',
     '<<extend>>: Reset Password extends Login (only when the user forgot it)',
     'Associations are plain lines (UML: no arrowheads between actor and use case)'],
    'Explain include vs extend if asked. Each use case has a user story and acceptance criteria in the SRS.', [5.0, 1.1, 4.5, 4.0]);
  await backup('Backup: sequence diagram UC005', 'uc005_sd.png',
    ['Request Service: the elderly user fills the request form',
     'App sends POST /api/requests with the JWT token',
     'Server validates it, saves the request, then calls the recommendation engine',
     'Engine filters and scores caregivers, stores the Top 5',
     'App shows the ranked list; the elderly user chooses one and the caregiver is notified (push + Socket.IO)'],
    'Walk through the messages from left to right: actor, app (view, view model, repository), API, service, database.', [5.0, 1.1, 4.5, 4.0]);
  await backup('Backup: sequence diagram UC003', 'uc003_sd.png',
    ['Trigger SOS: press and hold for 3 seconds; the phone reads the GPS location',
     'Online: POST /api/sos; the server saves the alert and notifies the family and the caregiver (push + live banner)',
     'Offline: the app sends an SMS to the emergency contact instead',
     'Family marks the alert as handled; the elderly user can cancel a false alarm'],
    'Mention the measured delivery time: at most 108 ms on the server side.', [5.0, 1.1, 4.5, 4.0]);
  await backup('Backup: system architecture', 'sdd_architecture.png', null,
    'Three layers: presentation (Android, MVVM), business logic (Express: routes, services, recommendation engine, wellbeing model, notifier), data (MySQL). External: FCM, Brevo e-mail, mobile network for SMS.',
    [0.5, 1.15, 9.0, 3.9]);
  await backup('Backup: database (ERD)', 'sdd_erd.png', null,
    '16 tables. Main ones: users, caregiver_profile, service_request, caregiver_recommendation, sos_alert, medication, medication_log, family_link, chat_message, notification.',
    [0.5, 1.15, 9.0, 3.9]);
  const ai = pres.addSlide({ masterName: 'ELDERA_CONTENT', sectionTitle: 'Backup' });
  ai.addText('Backup: how the two AI models work', { placeholder: 'title' });
  card(ai, 0.5, 1.2, 4.4, 3.85); card(ai, 5.1, 1.2, 4.4, 3.85);
  text(ai, 'Caregiver recommendation', { x: 0.7, y: 1.35, w: 4.0, h: 0.4, fontSize: 17, bold: true, color: C.text2 });
  text(ai, [
    { text: 'Filter: ', options: { bold: true } }, { text: 'approved, available, free at that time, within 10 km (Haversine)', options: { breakLine: true } },
    { text: 'Score 0-100 = ', options: { bold: true } }, { text: '43% proximity + 36% rating + 21% experience', options: { breakLine: true } },
    { text: 'proximity = 1 - distance / 10 km; rating = average / 5 (new = 3); experience = years / 20', options: { color: C.accent5, breakLine: true } },
    { text: 'Rank: ', options: { bold: true } }, { text: 'best score first, then rating, then distance; Top 5 kept', options: { breakLine: true } },
    { text: 'Forwarding: ', options: { bold: true } }, { text: 'if a caregiver declines, the next one gets the request' },
  ], { x: 0.7, y: 1.85, w: 4.0, h: 3.1, fontSize: 12.5, paraSpaceAfter: 6 });
  text(ai, 'Wellbeing risk score', { x: 5.3, y: 1.35, w: 4.0, h: 0.4, fontSize: 17, bold: true, color: C.text2 });
  text(ai, [
    { text: 'Score 0-100 = ', options: { bold: true } }, { text: 'mood 30 + missed medicines 25 + SOS 15 + inactivity 15 + abnormal readings 15', options: { breakLine: true } },
    { text: 'Window: ', options: { bold: true } }, { text: 'last 3 days (SOS: last 7 days)', options: { breakLine: true } },
    { text: 'Levels: ', options: { bold: true } }, { text: 'low < 30 ≤ keep an eye < 60 ≤ high', options: { breakLine: true } },
    { text: 'Explainable: ', options: { bold: true } }, { text: 'every point comes from one factor, shown to the family as a sentence', options: { breakLine: true } },
    { text: 'An early warning for the family, not a medical diagnosis', options: { color: C.accent5 } },
  ], { x: 5.3, y: 1.85, w: 4.0, h: 3.1, fontSize: 12.5, paraSpaceAfter: 6 });
  ai.addNotes('Why rules and not machine learning: there was no real data to train on, and rules are explainable and testable (boundary value tests on the 10 km radius and the score levels). ' +
    'Weights come from the FYP 1 survey priorities: distance first, then rating, then experience; availability became a filter, so the remaining weights were re-normalised (30/70, 25/70, 15/70).');

  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(process.env.APPLY_THEME);
  await applyTheme(OUT, THEME);
  console.log('saved', OUT);
})();
