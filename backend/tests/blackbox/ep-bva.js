// Black-box testing with Equivalence Partitioning (EP) and Boundary Value Analysis (BVA).
// Every case is sent to the real API (Express + MySQL, separate eldera_test database) and the ACTUAL answer is
// recorded, so the results table in docs/testing/EP_BVA_RESULTS.md is produced by running the system, not written by hand.
// Run:  cd backend  &&  node tests/blackbox/ep-bva.js
require('../helpers/testEnv');
const fs = require('fs');
const path = require('path');
const { request, app, resetDb, registerAndLogin, newUserData, auth, pool } = require('../helpers/testUtils');
const { linkFamily, acceptedRequest, approvedCaregiver } = require('../helpers/careSetup');
const { assessSignals } = require('../../src/modules/wellbeing/wellbeing.model');
const { classify } = require('../../src/modules/health/health.service');

const rows = [];
const s = (n, ch = 'a') => ch.repeat(n);
const minutes = (m) => new Date(Date.now() + m * 60 * 1000).toISOString();
const days = (d) => new Date(Date.now() + d * 24 * 3600 * 1000).toISOString();

async function tc(id, uc, technique, input, expected, run) {
  let actual;
  try { actual = String(await run()); } catch (e) { actual = `error: ${e.message}`; }
  rows.push({ id, uc, technique, input, expected: String(expected), actual, pass: actual === String(expected) });
}

(async () => {
  await resetDb();
  const reg = (over) => request(app).post('/api/auth/register').send(newUserData('elderly', over)).then((r) => r.status);
  const regCg = (over) => request(app).post('/api/auth/register').send(newUserData('caregiver', over)).then((r) => r.status);

  // ---------------------------------------------------------------- UC001 Register
  await tc('BB-01', 'UC001 Register', 'BVA (min-1)', 'Name with 1 character', 400, () => reg({ name: 'A' }));
  await tc('BB-02', 'UC001 Register', 'BVA (min)', 'Name with 2 characters', 201, () => reg({ name: 'Al' }));
  await tc('BB-03', 'UC001 Register', 'BVA (max)', 'Name with 100 characters', 201, () => reg({ name: s(100) }));
  await tc('BB-04', 'UC001 Register', 'BVA (max+1)', 'Name with 101 characters', 400, () => reg({ name: s(101) }));
  await tc('BB-05', 'UC001 Register', 'BVA (min-1)', 'Password with 7 characters "Abcdef1"', 400, () => reg({ password: 'Abcdef1', confirmPassword: 'Abcdef1' }));
  await tc('BB-06', 'UC001 Register', 'BVA (min)', 'Password with 8 characters "Abcdefg1"', 201, () => reg({ password: 'Abcdefg1', confirmPassword: 'Abcdefg1' }));
  await tc('BB-07', 'UC001 Register', 'BVA (max)', 'Password with 72 characters', 201, () => reg({ password: `${s(71)}1`, confirmPassword: `${s(71)}1` }));
  await tc('BB-08', 'UC001 Register', 'BVA (max+1)', 'Password with 73 characters', 400, () => reg({ password: `${s(72)}1`, confirmPassword: `${s(72)}1` }));
  await tc('BB-09', 'UC001 Register', 'EP (invalid class)', 'Password without a digit "Abcdefgh"', 400, () => reg({ password: 'Abcdefgh', confirmPassword: 'Abcdefgh' }));
  await tc('BB-10', 'UC001 Register', 'EP (invalid class)', 'Password without a letter "12345678"', 400, () => reg({ password: '12345678', confirmPassword: '12345678' }));
  await tc('BB-11', 'UC001 Register', 'EP (invalid class)', 'Confirm password different', 400, () => reg({ confirmPassword: 'Other1234' }));
  await tc('BB-12', 'UC001 Register', 'BVA (min-1)', 'Username with 2 characters "ab"', 400, () => reg({ username: 'ab' }));
  await tc('BB-13', 'UC001 Register', 'BVA (min)', 'Username with 3 characters "abc"', 201, () => reg({ username: 'abc' }));
  await tc('BB-14', 'UC001 Register', 'BVA (max)', 'Username with 30 characters', 201, () => reg({ username: `u${s(29, 'b')}` }));
  await tc('BB-15', 'UC001 Register', 'BVA (max+1)', 'Username with 31 characters', 400, () => reg({ username: `u${s(30, 'c')}` }));
  await tc('BB-16', 'UC001 Register', 'EP (invalid class)', 'Username starting with a digit "1zahra"', 400, () => reg({ username: '1zahra' }));
  await tc('BB-17', 'UC001 Register', 'BVA (min-1)', 'Phone with 6 digits', 400, () => reg({ phoneNumber: '077012' }));
  await tc('BB-18', 'UC001 Register', 'BVA (min)', 'Phone with 7 digits', 201, () => reg({ phoneNumber: '0770123' }));
  await tc('BB-19', 'UC001 Register', 'BVA (max)', 'Phone with 15 digits', 201, () => reg({ phoneNumber: '077012345678901' }));
  await tc('BB-20', 'UC001 Register', 'BVA (max+1)', 'Phone with 16 digits', 400, () => reg({ phoneNumber: '0770123456789012' }));
  await tc('BB-21', 'UC001 Register', 'EP (invalid class)', 'Email without "@" ("zahra.mail.com")', 400, () => reg({ email: 'zahra.mail.com' }));
  await tc('BB-22', 'UC001 Register', 'EP (invalid class)', 'Email already used', 409, async () => { const d = newUserData('elderly'); await request(app).post('/api/auth/register').send(d); return reg({ email: d.email }); });
  await tc('BB-23', 'UC001 Register', 'EP (invalid class)', 'Role "admin" (not allowed to self-register)', 400, () => reg({ userType: 'admin' }));
  await tc('BB-24', 'UC001 Register', 'BVA (min-1)', 'Caregiver experience -1 years', 400, () => regCg({ experienceYears: -1 }));
  await tc('BB-25', 'UC001 Register', 'BVA (min)', 'Caregiver experience 0 years', 201, () => regCg({ experienceYears: 0 }));
  await tc('BB-26', 'UC001 Register', 'BVA (max)', 'Caregiver experience 60 years', 201, () => regCg({ experienceYears: 60 }));
  await tc('BB-27', 'UC001 Register', 'BVA (max+1)', 'Caregiver experience 61 years', 400, () => regCg({ experienceYears: 61 }));

  // ---------------------------------------------------------------- UC002 Login
  const u = newUserData('elderly'); await request(app).post('/api/auth/register').send(u);
  const login = (identifier, password = u.password) => request(app).post('/api/auth/login').send({ identifier, password }).then((r) => r.status);
  await tc('BB-28', 'UC002 Login', 'EP (valid class)', 'Correct email + password', 200, () => login(u.email));
  await tc('BB-29', 'UC002 Login', 'EP (valid class)', 'Correct phone number + password', 200, () => login(u.phoneNumber));
  await tc('BB-30', 'UC002 Login', 'EP (valid class)', 'Correct username + password', 200, () => login(u.username));
  await tc('BB-31', 'UC002 Login', 'EP (invalid class)', 'Correct username + wrong password', 401, () => login(u.username, 'Wrong1234'));
  await tc('BB-32', 'UC002 Login', 'EP (invalid class)', 'Unknown username', 401, () => login('nobody.here'));
  await tc('BB-33', 'UC002 Login', 'EP (invalid class)', 'Empty identifier', 400, () => login(''));

  // ---------------------------------------------------------------- UC005 / UC006 Request a service
  const el = await registerAndLogin('elderly');
  const req = (over) => request(app).post('/api/requests').set(auth(el.token)).send({
    requestType: 'service', serviceCategory: 'home_cleaning', scheduledAt: days(1), durationMinutes: 60,
    address: '12 Rose Street', latitude: 35.5617, longitude: 45.4329, ...over,
  }).then((r) => r.status);
  await tc('BB-34', 'UC005 Request service', 'BVA (min-1)', 'Duration 14 minutes', 400, () => req({ durationMinutes: 14 }));
  await tc('BB-35', 'UC005 Request service', 'BVA (min)', 'Duration 15 minutes', 201, () => req({ durationMinutes: 15 }));
  await tc('BB-36', 'UC005 Request service', 'BVA (max)', 'Duration 720 minutes (12 h)', 201, () => req({ durationMinutes: 720 }));
  await tc('BB-37', 'UC005 Request service', 'BVA (max+1)', 'Duration 721 minutes', 400, () => req({ durationMinutes: 721 }));
  await tc('BB-38', 'UC005 Request service', 'BVA (below min)', 'Time 14 minutes from now', 400, () => req({ scheduledAt: minutes(14) }));
  await tc('BB-39', 'UC005 Request service', 'BVA (just above min)', 'Time 16 minutes from now', 201, () => req({ scheduledAt: minutes(16) }));
  await tc('BB-40', 'UC005 Request service', 'BVA (just below max)', 'Time 59 days ahead', 201, () => req({ scheduledAt: days(59) }));
  await tc('BB-41', 'UC005 Request service', 'BVA (above max)', 'Time 61 days ahead', 400, () => req({ scheduledAt: days(61) }));
  await tc('BB-42', 'UC005 Request service', 'BVA (min-1)', 'Address with 2 characters', 400, () => req({ address: 'ab' }));
  await tc('BB-43', 'UC005 Request service', 'BVA (min)', 'Address with 3 characters', 201, () => req({ address: 'abc' }));
  await tc('BB-44', 'UC005 Request service', 'EP (invalid class)', 'Unknown service type "gardening"', 400, () => req({ serviceCategory: 'gardening' }));
  await tc('BB-45', 'UC006 Companionship', 'EP (valid class)', 'Companionship "Tea and a chat"', 201, () => req({ requestType: 'companionship', serviceCategory: undefined, activity: 'Tea and a chat' }));

  // ---------------------------------------------------------------- UC022 Rate caregiver
  const cg = await approvedCaregiver();
  const rate = async (stars) => {
    const id = await acceptedRequest(el.user.userId, cg.user.userId, 'completed');
    return request(app).post(`/api/requests/${id}/rating`).set(auth(el.token)).send({ stars }).then((r) => r.status);
  };
  await tc('BB-46', 'UC022 Rate caregiver', 'BVA (min-1)', '0 stars', 400, () => rate(0));
  await tc('BB-47', 'UC022 Rate caregiver', 'BVA (min)', '1 star', 200, () => rate(1));
  await tc('BB-48', 'UC022 Rate caregiver', 'BVA (max)', '5 stars', 200, () => rate(5));
  await tc('BB-49', 'UC022 Rate caregiver', 'BVA (max+1)', '6 stars', 400, () => rate(6));
  await tc('BB-50', 'UC022 Rate caregiver', 'EP (invalid class)', '3.5 stars (not a whole number)', 400, () => rate(3.5));

  // ---------------------------------------------------------------- UC023 Medicines
  const med = (over) => request(app).post('/api/medications').set(auth(el.token)).send({ name: 'Metformin', dosage: '500 mg', times: ['08:00'], ...over }).then((r) => r.status);
  await tc('BB-51', 'UC023 Add medicine', 'BVA (min-1)', 'Medicine name with 1 character', 400, () => med({ name: 'M' }));
  await tc('BB-52', 'UC023 Add medicine', 'BVA (min)', 'Medicine name with 2 characters', 201, () => med({ name: 'Me' }));
  await tc('BB-53', 'UC023 Add medicine', 'BVA (max)', 'Dosage with 50 characters', 201, () => med({ dosage: s(50) }));
  await tc('BB-54', 'UC023 Add medicine', 'BVA (max+1)', 'Dosage with 51 characters', 400, () => med({ dosage: s(51) }));
  await tc('BB-55', 'UC023 Add medicine', 'BVA (min-1)', 'No time (0 times)', 400, () => med({ times: [] }));
  await tc('BB-56', 'UC023 Add medicine', 'BVA (max)', '6 times a day', 201, () => med({ times: ['06:00', '09:00', '12:00', '15:00', '18:00', '21:00'] }));
  await tc('BB-57', 'UC023 Add medicine', 'BVA (max+1)', '7 times a day', 400, () => med({ times: ['06:00', '08:00', '10:00', '12:00', '14:00', '16:00', '18:00'] }));
  await tc('BB-58', 'UC023 Add medicine', 'BVA (max)', 'Time "23:59"', 201, () => med({ times: ['23:59'] }));
  await tc('BB-59', 'UC023 Add medicine', 'BVA (max+1)', 'Time "24:00"', 400, () => med({ times: ['24:00'] }));

  // ---------------------------------------------------------------- UC018 Link family / UC011 Chat
  const fam = await registerAndLogin('family');
  const link = (identifier, relationship) => request(app).post('/api/links').set(auth(fam.token)).send({ identifier, relationship }).then((r) => r.status);
  await tc('BB-60', 'UC018 Link elderly', 'BVA (min-1)', 'Relationship with 1 character', 400, () => link(el.user.username, 'S'));
  await tc('BB-61', 'UC018 Link elderly', 'BVA (max+1)', 'Relationship with 51 characters', 400, () => link(el.user.username, s(51)));
  await tc('BB-62', 'UC018 Link elderly', 'EP (invalid class)', 'Unknown elderly user', 404, () => link('nobody.here', 'Son'));
  await tc('BB-63', 'UC018 Link elderly', 'BVA (min) + EP valid', 'Existing username, relationship "So" (2 characters)', 201, () => link(el.user.username, 'So'));
  await linkFamily(fam.user.userId, el.user.userId, 'approved').catch(() => pool.query("UPDATE family_link SET status = 'approved' WHERE family_id = ?", [fam.user.userId]));
  const chat = (content) => request(app).post(`/api/chat/${el.user.userId}/messages`).set(auth(fam.token)).send({ content }).then((r) => r.status);
  await tc('BB-64', 'UC011 Chat', 'EP (invalid class)', 'Empty message', 400, () => chat(''));
  await tc('BB-65', 'UC011 Chat', 'BVA (max)', 'Message with 1000 characters', 201, () => chat(s(1000)));
  await tc('BB-66', 'UC011 Chat', 'BVA (max+1)', 'Message with 1001 characters', 400, () => chat(s(1001)));

  // ---------------------------------------------------------------- UC003 SOS
  const sosEl = await registerAndLogin('elderly');
  const sos = (body) => request(app).post('/api/sos').set(auth(sosEl.token)).send(body).then((r) => r.status);
  await tc('BB-67', 'UC003 SOS', 'BVA (max+1)', 'Latitude 91', 400, () => sos({ latitude: 91, longitude: 45 }));
  await tc('BB-68', 'UC003 SOS', 'EP (invalid class)', 'Latitude without longitude', 400, () => sos({ latitude: 35.5 }));
  await tc('BB-69', 'UC003 SOS', 'BVA (max)', 'Latitude 90, longitude 180', 201, () => sos({ latitude: 90, longitude: 180 }));

  // ---------------------------------------------------------------- CR-35 Mood, CR-41 Health readings
  const mood = (m, date = new Date().toISOString().slice(0, 10)) => request(app).post('/api/moods').set(auth(el.token)).send({ mood: m, date }).then((r) => r.status);
  await tc('BB-70', 'CR-35 Mood check-in', 'EP (valid class)', 'Mood "not_well"', 200, () => mood('not_well'));
  await tc('BB-71', 'CR-35 Mood check-in', 'EP (invalid class)', 'Mood "happy" (not a choice)', 400, () => mood('happy'));
  await tc('BB-72', 'CR-35 Mood check-in', 'EP (invalid class)', 'Date "21/11/2026" (wrong format)', 400, () => mood('good', '21/11/2026'));
  const bp = (systolic, diastolic) => request(app).post('/api/vitals/readings').set(auth(el.token)).send({ type: 'blood_pressure', systolic, diastolic }).then((r) => r.status);
  const sugar = (v) => request(app).post('/api/vitals/readings').set(auth(el.token)).send({ type: 'blood_sugar', sugar: v, sugarContext: 'random' }).then((r) => r.status);
  await tc('BB-73', 'CR-41 Health reading', 'BVA (min-1)', 'Systolic 49 mmHg', 400, () => bp(49, 40));
  await tc('BB-74', 'CR-41 Health reading', 'BVA (min)', 'Systolic 50 mmHg', 201, () => bp(50, 40));
  await tc('BB-75', 'CR-41 Health reading', 'BVA (max)', 'Systolic 260 mmHg', 201, () => bp(260, 150));
  await tc('BB-76', 'CR-41 Health reading', 'BVA (max+1)', 'Systolic 261 mmHg', 400, () => bp(261, 150));
  await tc('BB-77', 'CR-41 Health reading', 'EP (invalid class)', 'Top number not bigger than bottom (80/90)', 400, () => bp(80, 90));
  await tc('BB-78', 'CR-41 Health reading', 'BVA (min-1)', 'Blood sugar 19 mg/dL', 400, () => sugar(19));
  await tc('BB-79', 'CR-41 Health reading', 'BVA (max)', 'Blood sugar 600 mg/dL', 201, () => sugar(600));
  await tc('BB-80', 'CR-41 Health reading', 'BVA (max+1)', 'Blood sugar 601 mg/dL', 400, () => sugar(601));
  await tc('BB-81', 'CR-41 Reading class', 'BVA (just below high)', 'Blood pressure 139/89 → class', 'normal', () => classify({ type: 'blood_pressure', systolic: 139, diastolic: 89 }));
  await tc('BB-82', 'CR-41 Reading class', 'BVA (high limit)', 'Blood pressure 140/80 → class', 'high', () => classify({ type: 'blood_pressure', systolic: 140, diastolic: 80 }));
  await tc('BB-83', 'CR-41 Reading class', 'BVA (low limit)', 'Blood pressure 89/70 → class', 'low', () => classify({ type: 'blood_pressure', systolic: 89, diastolic: 70 }));
  await tc('BB-84', 'CR-41 Reading class', 'BVA (fasting high limit)', 'Fasting sugar 130 / 131 → classes', 'normal/high', () => `${classify({ type: 'blood_sugar', sugar: 130, sugarContext: 'fasting' })}/${classify({ type: 'blood_sugar', sugar: 131, sugarContext: 'fasting' })}`);

  // ---------------------------------------------------------------- CR-39 Wellbeing level
  const level = (sig) => assessSignals({ dueDoses: 0, readings: 0, ...sig }).level;
  await tc('BB-85', 'CR-39 Wellbeing', 'BVA (29 → low)', 'Score 29 (2 "Not well" days + 7/20 doses missed)', 'low', () => level({ notWellDays: 2, missedDoses: 7, dueDoses: 20 }));
  await tc('BB-86', 'CR-39 Wellbeing', 'BVA (30 → medium)', 'Score 30 (3 "Not well" days)', 'medium', () => level({ notWellDays: 3 }));
  await tc('BB-87', 'CR-39 Wellbeing', 'BVA (55 → medium)', 'Score 55 (3 "Not well" days + all doses missed)', 'medium', () => level({ notWellDays: 3, missedDoses: 1, dueDoses: 1 }));
  await tc('BB-88', 'CR-39 Wellbeing', 'BVA (63 → high)', 'Score 63 (as above + 30 h without using the app)', 'high', () => level({ notWellDays: 3, missedDoses: 1, dueDoses: 1, hoursInactive: 30 }));

  // ---------------------------------------------------------------- report
  const passed = rows.filter((r) => r.pass).length;
  const esc = (t) => String(t).replace(/\|/g, '\\|');
  const md = [
    '# Black-box test results: Equivalence Partitioning and Boundary Value Analysis',
    '',
    `Produced by \`backend/tests/blackbox/ep-bva.js\` on ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC against the real API`,
    '(Express + MySQL, separate `eldera_test` database). "Actual" is the HTTP status (or the class / level) the system really',
    'returned. EP = one representative of a valid or invalid input class; BVA = values on and just outside each limit.',
    '',
    `**Result: ${passed} of ${rows.length} test cases passed.**`,
    '',
    '| ID | Use case | Technique | Input | Expected | Actual | Result |',
    '|---|---|---|---|---|---|---|',
    ...rows.map((r) => `| ${r.id} | ${esc(r.uc)} | ${esc(r.technique)} | ${esc(r.input)} | ${esc(r.expected)} | ${esc(r.actual)} | ${r.pass ? 'Pass' : '**Fail**'} |`),
    '',
  ].join('\n');
  fs.writeFileSync(path.join(__dirname, '..', '..', '..', 'docs', 'testing', 'EP_BVA_RESULTS.md'), md);
  console.log(`EP/BVA: ${passed}/${rows.length} passed`);
  rows.filter((r) => !r.pass).forEach((r) => console.log('FAIL', r.id, r.input, 'expected', r.expected, 'got', r.actual));
  await pool.end();
})().catch(async (e) => { console.error(e); await pool.end(); process.exit(1); });
