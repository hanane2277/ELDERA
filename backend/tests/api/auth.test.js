// API tests: UC001 Register, UC002 Login, JWT authentication.
const jwt = require('jsonwebtoken');
const { app, pool, request, resetDb, newUserData, register, login, adminToken, auth, ADMIN } = require('../helpers/testUtils');

beforeAll(resetDb);
afterAll(() => pool.end());

describe('UC001 Register', () => {
  test('TC001_01 elderly user registers with valid data -> 201, no token, no password in response', async () => {
    const data = newUserData('elderly');
    const res = await request(app).post('/api/auth/register').send(data);
    expect(res.status).toBe(201);
    expect(res.body.message).toMatch(/Please log in/);
    expect(res.body.token).toBeUndefined();
    expect(res.body.user).toMatchObject({ email: data.email, userType: 'elderly', isActive: true, medicalNotes: 'Diabetes' });
    expect(JSON.stringify(res.body)).not.toMatch(/password/i);
  });

  test('stored password is a bcrypt hash, never plain text', async () => {
    const user = await register('family');
    const [[row]] = await pool.query('SELECT password_hash FROM users WHERE user_id = ?', [user.userId]);
    expect(row.password_hash).toMatch(/^\$2[aby]\$/);
    expect(row.password_hash).not.toBe(user.password);
  });

  test('new caregiver starts as pending approval and unavailable', async () => {
    const user = await register('caregiver');
    expect(user).toMatchObject({ approvalStatus: 'pending', isAvailable: false, experienceYears: 5, ratingAvg: null });
  });

  test('fields of another role are ignored (caregiver cannot store medical notes)', async () => {
    const user = await register('caregiver', { medicalNotes: 'x' });
    const [[row]] = await pool.query('SELECT medical_notes FROM users WHERE user_id = ?', [user.userId]);
    expect(row.medical_notes).toBeNull();
  });

  test('email is stored in lower case and trimmed', async () => {
    const user = await register('elderly', { email: '  Mixed.Case@Test.LOCAL ' });
    expect(user.email).toBe('mixed.case@test.local');
  });

  test('cannot register as admin (CR-10)', async () => {
    const res = await request(app).post('/api/auth/register').send(newUserData('admin'));
    expect(res.status).toBe(400);
    expect(res.body.error.code).toBe('VALIDATION_ERROR');
    expect(res.body.error.message).toBe('Role must be elderly, caregiver or family');
  });

  test('UC001 AF: duplicate email -> 409 EMAIL_TAKEN', async () => {
    const user = await register('elderly');
    const res = await request(app).post('/api/auth/register').send(newUserData('family', { email: user.email.toUpperCase() }));
    expect(res.status).toBe(409);
    expect(res.body.error.code).toBe('EMAIL_TAKEN');
  });

  test.each([
    ['invalid email format', { email: 'margaret' }, 'email', 'Email address is not valid'],
    ['password too short', { password: 'abc1234', confirmPassword: 'abc1234' }, 'password', 'Password must be at least 8 characters'],
    ['password without digit', { password: 'abcdefgh', confirmPassword: 'abcdefgh' }, 'password', 'Password must contain at least one digit'],
    ['confirm password mismatch', { confirmPassword: 'Secret999' }, 'confirmPassword', 'Passwords do not match'],
    ['phone with letters', { phoneNumber: '07abc' }, 'phoneNumber', 'Phone number must contain 7 to 15 digits'],
    ['phone too short (6 digits)', { phoneNumber: '123456' }, 'phoneNumber', 'Phone number must contain 7 to 15 digits'],
    ['name too short', { name: 'A' }, 'name', 'Name must be at least 2 characters'],
    ['latitude without longitude', { latitude: 35.5, longitude: undefined }, 'longitude', 'Latitude and longitude must be provided together'],
    ['latitude out of range', { latitude: 91, longitude: 45 }, 'latitude', 'Latitude must be between -90 and 90'],
    ['negative experience', { experienceYears: -1 }, 'experienceYears', 'Experience cannot be negative'],
  ])('TC001_02 invalid input: %s -> 400', async (_label, override, field, message) => {
    const userType = field === 'experienceYears' ? 'caregiver' : 'elderly';
    const res = await request(app).post('/api/auth/register').send(newUserData(userType, override));
    expect(res.status).toBe(400);
    expect(res.body.error.details).toEqual(expect.arrayContaining([{ field, message }]));
  });

  test('missing required fields -> 400 listing each field', async () => {
    const res = await request(app).post('/api/auth/register').send({});
    expect(res.status).toBe(400);
    const fields = res.body.error.details.map((d) => d.field);
    expect(fields).toEqual(expect.arrayContaining(['name', 'email', 'password', 'phoneNumber', 'userType']));
  });

  test('malformed JSON body -> 400', async () => {
    const res = await request(app).post('/api/auth/register').set('Content-Type', 'application/json').send('{"name":');
    expect(res.status).toBe(400);
    expect(res.body.error.code).toBe('VALIDATION_ERROR');
  });
});

describe('UC002 Login', () => {
  test('TC001_03 valid credentials -> 200 with JWT and role', async () => {
    const user = await register('elderly');
    const res = await request(app).post('/api/auth/login').send({ email: user.email, password: user.password });
    expect(res.status).toBe(200);
    expect(res.body.user).toMatchObject({ userId: user.userId, userType: 'elderly' });
    const payload = jwt.decode(res.body.token);
    expect(payload).toMatchObject({ sub: String(user.userId), role: 'elderly' });
    expect(payload.exp - payload.iat).toBe(7 * 24 * 3600);
  });

  test('seeded admin can log in', async () => {
    const res = await request(app).post('/api/auth/login').send(ADMIN);
    expect(res.status).toBe(200);
    expect(res.body.user.userType).toBe('admin');
  });

  test('login email is case-insensitive', async () => {
    const user = await register('family');
    await expect(login(user.email.toUpperCase(), user.password)).resolves.toEqual(expect.any(String));
  });

  test('TC001_04 wrong password and unknown email give the same 401 message', async () => {
    const user = await register('elderly');
    const wrong = await request(app).post('/api/auth/login').send({ email: user.email, password: 'WrongPass123' });
    const unknown = await request(app).post('/api/auth/login').send({ email: 'nobody@test.local', password: 'WrongPass123' });
    expect(wrong.status).toBe(401);
    expect(unknown.status).toBe(401);
    expect(wrong.body.error).toEqual({ code: 'INVALID_CREDENTIALS', message: 'Incorrect login details or password' });
    expect(unknown.body.error).toEqual(wrong.body.error);
  });

  test('empty email or password -> 400', async () => {
    const res = await request(app).post('/api/auth/login').send({ email: '', password: '' });
    expect(res.status).toBe(400);
  });

  test('pending caregiver can log in (sees waiting-for-approval screen in the app)', async () => {
    const user = await register('caregiver');
    const res = await request(app).post('/api/auth/login').send({ email: user.email, password: user.password });
    expect(res.status).toBe(200);
    expect(res.body.user.approvalStatus).toBe('pending');
  });

  test('deactivated account cannot log in -> 403', async () => {
    const user = await register('elderly');
    await pool.query('UPDATE users SET is_active = 0 WHERE user_id = ?', [user.userId]);
    const res = await request(app).post('/api/auth/login').send({ email: user.email, password: user.password });
    expect(res.status).toBe(403);
    expect(res.body.error.code).toBe('ACCOUNT_DEACTIVATED');
  });
});

describe('JWT authentication (GET /api/auth/me)', () => {
  test('valid token returns the current user', async () => {
    const token = await adminToken();
    const res = await request(app).get('/api/auth/me').set(auth(token));
    expect(res.status).toBe(200);
    expect(res.body.user.email).toBe(ADMIN.email);
  });

  test.each([
    ['no Authorization header', {}, 'Missing access token'],
    ['wrong scheme', { Authorization: 'Basic abc' }, 'Missing access token'],
    ['garbage token', { Authorization: 'Bearer not.a.token' }, 'Invalid access token'],
  ])('%s -> 401', async (_label, headers, message) => {
    const res = await request(app).get('/api/auth/me').set(headers);
    expect(res.status).toBe(401);
    expect(res.body.error.message).toBe(message);
  });

  test('token signed with another secret -> 401', async () => {
    const forged = jwt.sign({ sub: '1', role: 'admin' }, 'another-secret-another-secret-12345');
    const res = await request(app).get('/api/auth/me').set(auth(forged));
    expect(res.status).toBe(401);
  });

  test('expired token -> 401 with session-expired message', async () => {
    const expired = jwt.sign({ sub: '1', role: 'admin' }, process.env.JWT_SECRET, { expiresIn: -10 });
    const res = await request(app).get('/api/auth/me').set(auth(expired));
    expect(res.status).toBe(401);
    expect(res.body.error.message).toBe('Session expired, please log in again');
  });

  test('token of a user deactivated after login is rejected immediately -> 403', async () => {
    const user = await register('family');
    const token = await login(user.email, user.password);
    await pool.query('UPDATE users SET is_active = 0 WHERE user_id = ?', [user.userId]);
    const res = await request(app).get('/api/auth/me').set(auth(token));
    expect(res.status).toBe(403);
  });
});

describe('General', () => {
  test('health check reports database connected', async () => {
    const res = await request(app).get('/api/health');
    expect(res.status).toBe(200);
    expect(res.body).toMatchObject({ status: 'ok', database: 'connected' });
  });

  test('unknown route -> 404 JSON', async () => {
    const res = await request(app).get('/api/does-not-exist');
    expect(res.status).toBe(404);
    expect(res.body.error.code).toBe('NOT_FOUND');
  });
});
