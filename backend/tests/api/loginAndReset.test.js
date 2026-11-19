// API tests: login with email / phone / username (CR-25), Forgot Password (CR-26),
// required registration fields (CR-27).
const { app, pool, request, resetDb, newUserData, register, registerAndLogin, adminToken, auth, PASSWORD } = require('../helpers/testUtils');
const { outbox } = require('../../src/utils/mailer');
const passwordResetRepository = require('../../src/repositories/passwordResetRepository');

beforeAll(resetDb);
afterAll(() => pool.end());

const post = (path, body) => request(app).post(`/api/auth${path}`).send(body);

// Asks for a reset code and returns it from the test outbox.
async function requestCode(identifier, email) {
  outbox.length = 0;
  const res = await post('/forgot-password', { identifier });
  expect(res.status).toBe(200);
  const mail = outbox.find((m) => m.to === email);
  return mail.text.match(/\b(\d{6})\b/)[1];
}

describe('CR-27 Register: every field is required except the emergency contact name', () => {
  test('missing address -> 400 for every role', async () => {
    for (const role of ['elderly', 'caregiver', 'family']) {
      const res = await post('/register', newUserData(role, { address: '' }));
      expect(res.status).toBe(400);
      expect(res.body.error.details).toContainEqual({ field: 'address', message: 'Home address is required' });
    }
  });

  test('elderly without medical notes or emergency phone -> 400 listing both fields', async () => {
    const data = newUserData('elderly');
    delete data.medicalNotes;
    delete data.emergencyContactPhone;
    const res = await post('/register', data);
    expect(res.status).toBe(400);
    const fields = res.body.error.details.map((d) => d.field);
    expect(fields).toEqual(expect.arrayContaining(['medicalNotes', 'emergencyContactPhone']));
  });

  test('elderly without emergency contact name is accepted (the one optional field)', async () => {
    const data = newUserData('elderly');
    delete data.emergencyContactName;
    const res = await post('/register', data);
    expect(res.status).toBe(201);
    expect(res.body.user.emergencyContactName).toBeNull();
  });

  test('caregiver without experience or specialization -> 400', async () => {
    const data = newUserData('caregiver');
    delete data.experienceYears;
    delete data.specialization;
    const res = await post('/register', data);
    expect(res.status).toBe(400);
    const fields = res.body.error.details.map((d) => d.field);
    expect(fields).toEqual(expect.arrayContaining(['experienceYears', 'specialization']));
  });
});

describe('CR-25 Usernames and unique phone numbers', () => {
  test('username is stored in lowercase and returned', async () => {
    const res = await post('/register', newUserData('family', { username: 'Sara.K_90' }));
    expect(res.status).toBe(201);
    expect(res.body.user.username).toBe('sara.k_90');
  });

  test.each([
    ['ab', 'too short'],
    ['1sara', 'starts with a digit'],
    ['sara khan', 'contains a space'],
    ['sara@home', 'contains @'],
  ])('invalid username "%s" (%s) -> 400', async (username) => {
    const res = await post('/register', newUserData('family', { username }));
    expect(res.status).toBe(400);
    expect(res.body.error.details[0].field).toBe('username');
  });

  test('missing username -> 400', async () => {
    const data = newUserData('family');
    delete data.username;
    const res = await post('/register', data);
    expect(res.status).toBe(400);
    expect(res.body.error.details[0]).toEqual({ field: 'username', message: 'Username is required' });
  });

  test('duplicate username -> 409 USERNAME_TAKEN (case-insensitive)', async () => {
    await register('family', { username: 'mariam' });
    const res = await post('/register', newUserData('family', { username: 'Mariam' }));
    expect(res.status).toBe(409);
    expect(res.body.error.code).toBe('USERNAME_TAKEN');
    expect(res.body.error.details).toEqual([{ field: 'username', message: 'This username is already taken' }]);
  });

  test('duplicate phone number -> 409 PHONE_TAKEN', async () => {
    await register('family', { phoneNumber: '07501112233' });
    const res = await post('/register', newUserData('family', { phoneNumber: '0750 111 2233' }));
    expect(res.status).toBe(409);
    expect(res.body.error.code).toBe('PHONE_TAKEN');
  });

  test('changing your phone to another user\'s number -> 409', async () => {
    await register('family', { phoneNumber: '07502223344' });
    const { token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({ phoneNumber: '07502223344' });
    expect(res.status).toBe(409);
    expect(res.body.error.code).toBe('PHONE_TAKEN');
  });

  test('admin can change a username, but not to one that is taken', async () => {
    const admin = await adminToken();
    await register('family', { username: 'taken.name' });
    const target = await register('family');
    const ok = await request(app).put(`/api/admin/users/${target.userId}`).set(auth(admin)).send({ username: 'New.Name' });
    expect(ok.status).toBe(200);
    expect(ok.body.user.username).toBe('new.name');
    const clash = await request(app).put(`/api/admin/users/${target.userId}`).set(auth(admin)).send({ username: 'taken.name' });
    expect(clash.status).toBe(409);
  });
});

describe('CR-25 Login with email, phone number or username', () => {
  let user;
  beforeAll(async () => { user = await register('elderly', { username: 'grandma.zahra', phoneNumber: '+9647701112222' }); });

  test.each([
    ['email', () => user.email],
    ['email in capitals', () => user.email.toUpperCase()],
    ['username', () => 'grandma.zahra'],
    ['username in capitals', () => 'Grandma.Zahra'],
    ['phone number', () => '+9647701112222'],
    ['phone number with spaces', () => '+964 770 111 2222'],
  ])('login with %s -> 200 and a token', async (_label, identifier) => {
    const res = await post('/login', { identifier: identifier(), password: PASSWORD });
    expect(res.status).toBe(200);
    expect(res.body.token).toEqual(expect.any(String));
    expect(res.body.user.userId).toBe(user.userId);
  });

  test('older app versions that send { email, password } still work', async () => {
    const res = await post('/login', { email: user.email, password: PASSWORD });
    expect(res.status).toBe(200);
  });

  test('wrong password for a username -> 401 with the same message as an unknown account', async () => {
    const wrong = await post('/login', { identifier: 'grandma.zahra', password: 'WrongPass1' });
    const unknown = await post('/login', { identifier: 'nobody.here', password: 'WrongPass1' });
    expect(wrong.status).toBe(401);
    expect(unknown.body.error).toEqual(wrong.body.error);
  });

  test('empty identifier -> 400', async () => {
    const res = await post('/login', { identifier: '  ', password: PASSWORD });
    expect(res.status).toBe(400);
    expect(res.body.error.message).toBe('Please enter your email, phone number or username');
  });
});

describe('CR-26 Forgot Password', () => {
  test('a code is e-mailed; the same answer is given for an unknown account', async () => {
    const user = await register('family');
    outbox.length = 0;
    const known = await post('/forgot-password', { identifier: user.username });
    const unknown = await post('/forgot-password', { identifier: 'no.such.user' });
    expect(known.status).toBe(200);
    expect(unknown.status).toBe(200);
    expect(unknown.body).toEqual(known.body);
    expect(outbox).toHaveLength(1);
    expect(outbox[0].to).toBe(user.email);
    expect(outbox[0].text).toMatch(/\b\d{6}\b/);
  });

  test('the code is stored only as a hash', async () => {
    const user = await register('family');
    const code = await requestCode(user.email, user.email);
    const [rows] = await pool.query('SELECT code_hash FROM password_reset WHERE user_id = ?', [user.userId]);
    expect(rows[0].code_hash).toHaveLength(64);
    expect(rows[0].code_hash).not.toContain(code);
  });

  test('correct code -> new password works, old password and reused code do not', async () => {
    const user = await register('elderly');
    const code = await requestCode(user.phoneNumber, user.email);
    const body = { identifier: user.phoneNumber, code, newPassword: 'NewSecret456', confirmNewPassword: 'NewSecret456' };
    const res = await post('/reset-password', body);
    expect(res.status).toBe(200);
    expect((await post('/login', { identifier: user.email, password: 'NewSecret456' })).status).toBe(200);
    expect((await post('/login', { identifier: user.email, password: PASSWORD })).status).toBe(401);
    const again = await post('/reset-password', { ...body, newPassword: 'Other789xx', confirmNewPassword: 'Other789xx' });
    expect(again.status).toBe(400);
  });

  test('wrong code -> 400 on the code field', async () => {
    const user = await register('family');
    const code = await requestCode(user.username, user.email);
    const wrongCode = code === '000000' ? '111111' : '000000';
    const res = await post('/reset-password', { identifier: user.username, code: wrongCode, newPassword: 'NewSecret456', confirmNewPassword: 'NewSecret456' });
    expect(res.status).toBe(400);
    expect(res.body.error.details).toEqual([{ field: 'code', message: 'The code is wrong or has expired' }]);
  });

  test('after 5 wrong guesses even the right code is refused', async () => {
    const user = await register('family');
    const code = await requestCode(user.username, user.email);
    const wrongCode = code === '000000' ? '111111' : '000000';
    const body = { identifier: user.username, newPassword: 'NewSecret456', confirmNewPassword: 'NewSecret456' };
    for (let i = 0; i < 5; i += 1) await post('/reset-password', { ...body, code: wrongCode });
    const res = await post('/reset-password', { ...body, code });
    expect(res.status).toBe(400);
  });

  test('an expired code is refused', async () => {
    const user = await register('family');
    const code = await requestCode(user.username, user.email);
    await passwordResetRepository.expireAllForUser(user.userId);
    const res = await post('/reset-password', { identifier: user.username, code, newPassword: 'NewSecret456', confirmNewPassword: 'NewSecret456' });
    expect(res.status).toBe(400);
  });

  test('requesting a new code cancels the old one', async () => {
    const user = await register('family');
    const first = await requestCode(user.username, user.email);
    let second = await requestCode(user.username, user.email);
    while (second === first) second = await requestCode(user.username, user.email);
    const body = { identifier: user.username, newPassword: 'NewSecret456', confirmNewPassword: 'NewSecret456' };
    expect((await post('/reset-password', { ...body, code: first })).status).toBe(400);
    expect((await post('/reset-password', { ...body, code: second })).status).toBe(200);
  });

  test('new password must follow the password rules and match', async () => {
    const user = await register('family');
    const code = await requestCode(user.username, user.email);
    const res = await post('/reset-password', { identifier: user.username, code, newPassword: 'short', confirmNewPassword: 'other' });
    expect(res.status).toBe(400);
    const fields = res.body.error.details.map((d) => d.field);
    expect(fields).toEqual(expect.arrayContaining(['newPassword', 'confirmNewPassword']));
  });

  test('code must be 6 digits -> 400', async () => {
    const res = await post('/reset-password', { identifier: 'someone', code: '12ab', newPassword: 'NewSecret456', confirmNewPassword: 'NewSecret456' });
    expect(res.status).toBe(400);
    expect(res.body.error.details[0]).toEqual({ field: 'code', message: 'The code has 6 digits' });
  });

  test('a deactivated account gets no code', async () => {
    const admin = await adminToken();
    const user = await register('family');
    await request(app).patch(`/api/admin/users/${user.userId}/deactivate`).set(auth(admin));
    outbox.length = 0;
    const res = await post('/forgot-password', { identifier: user.email });
    expect(res.status).toBe(200);
    expect(outbox).toHaveLength(0);
  });

  test('more than 5 codes in an hour -> 429', async () => {
    const user = await register('family');
    for (let i = 0; i < 5; i += 1) await post('/forgot-password', { identifier: user.username });
    const res = await post('/forgot-password', { identifier: user.username });
    expect(res.status).toBe(429);
    expect(res.body.error.code).toBe('TOO_MANY_CODES');
  });
});
