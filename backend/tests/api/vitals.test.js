// CR-41 Blood pressure and blood sugar readings: ranges, who may enter them, family alert, wellbeing score.
const { request, app, resetDb, registerAndLogin, auth, pool } = require('../helpers/testUtils');
const { linkFamily, acceptedRequest, approvedCaregiver, notificationsOf } = require('../helpers/careSetup');
const { classify } = require('../../src/modules/health/health.service');
const wellbeing = require('../../src/modules/wellbeing/wellbeing.service');

beforeAll(resetDb);
afterAll(() => pool.end());

const post = (token, body) => request(app).post('/api/vitals/readings').set(auth(token)).send(body);
const bp = (systolic, diastolic, extra = {}) => ({ type: 'blood_pressure', systolic, diastolic, ...extra });
const sugar = (value, sugarContext, extra = {}) => ({ type: 'blood_sugar', sugar: value, sugarContext, ...extra });

describe('CR-41 ranges (EP / BVA)', () => {
  test.each([
    [bp(139, 89), 'normal'], [bp(140, 80), 'high'], [bp(120, 90), 'high'],
    [bp(90, 60), 'normal'], [bp(89, 70), 'low'], [bp(100, 59), 'low'],
  ])('blood pressure %o -> %s', (r, expected) => expect(classify(r)).toBe(expected));

  test.each([
    [sugar(70, 'fasting'), 'normal'], [sugar(69, 'fasting'), 'low'],
    [sugar(130, 'fasting'), 'normal'], [sugar(131, 'fasting'), 'high'],
    [sugar(180, 'after_meal'), 'normal'], [sugar(181, 'after_meal'), 'high'],
    [sugar(200, 'random'), 'normal'], [sugar(201, 'random'), 'high'],
  ])('blood sugar %o -> %s', (r, expected) => expect(classify(r)).toBe(expected));
});

describe('CR-41 readings', () => {
  let elderly; let relative;
  beforeAll(async () => {
    elderly = await registerAndLogin('elderly');
    relative = await registerAndLogin('family');
    await linkFamily(relative.user.userId, elderly.user.userId);
  });

  test('a normal reading is saved and listed; nobody is alarmed', async () => {
    const res = await post(elderly.token, bp(128, 82, { note: 'After a walk' }));
    expect(res.status).toBe(201);
    expect(res.body.message).toBe('Saved. This reading is in the normal range.');
    expect(res.body.reading).toMatchObject({ type: 'blood_pressure', systolic: 128, diastolic: 82, status: 'normal', note: 'After a walk' });
    expect(await notificationsOf(relative.user.userId, 'health_alert')).toHaveLength(0);
    const list = await request(app).get('/api/vitals/readings').set(auth(elderly.token));
    expect(list.body.readings).toHaveLength(1);
    expect(list.body.latest.bloodPressure.systolic).toBe(128);
    expect(list.body.latest.bloodSugar).toBeNull();
  });

  test('a high reading tells the family and counts in the wellbeing score', async () => {
    const res = await post(elderly.token, sugar(250, 'fasting'));
    expect(res.body.reading.status).toBe('high');
    expect(res.body.message).toBe('Saved. This reading is high; your family has been told.');
    const [n] = await notificationsOf(relative.user.userId, 'health_alert');
    expect(n.title).toBe(`${elderly.user.name}'s blood sugar is high`);
    expect(n.message).toBe(`${elderly.user.name}'s blood sugar was 250 mg/dL (before eating), which is higher than normal.`);
    const a = await wellbeing.assess(elderly.user.userId);
    expect(a.signals).toMatchObject({ readings: 2, abnormalReadings: 1 });
    expect(a.factors.find((f) => f.key === 'vitals').points).toBe(8); // 15 x 1/2
    expect(a.reasons).toContain('1 of 2 health readings out of the normal range');
  });

  test('a family member enters a reading for their relative; the overview shows the latest', async () => {
    const res = await post(relative.token, bp(85, 55, { elderlyId: elderly.user.userId }));
    expect(res.status).toBe(201);
    expect(res.body.reading).toMatchObject({ status: 'low', recordedBy: relative.user.name });
    expect(await notificationsOf(relative.user.userId, 'health_alert')).toHaveLength(1); // not told about their own entry
    const o = await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(relative.token));
    expect(o.body.health.bloodPressure).toMatchObject({ systolic: 85, status: 'low' });
    expect(o.body.health.bloodSugar).toMatchObject({ sugar: 250, sugarContext: 'fasting' });
  });

  test('access: the caregiver working for them now may add; others may not', async () => {
    const cg = await approvedCaregiver();
    const stranger = await registerAndLogin('family');
    expect((await post(cg.token, bp(120, 80, { elderlyId: elderly.user.userId }))).status).toBe(403);
    await acceptedRequest(elderly.user.userId, cg.user.userId, 'in_progress');
    expect((await post(cg.token, bp(120, 80, { elderlyId: elderly.user.userId }))).status).toBe(201);
    expect((await post(stranger.token, bp(120, 80, { elderlyId: elderly.user.userId }))).status).toBe(403);
    expect((await post(relative.token, bp(120, 80))).status).toBe(400); // whose reading?
  });

  test.each([
    [bp(49, 40), 'The top number (systolic) must be 50 to 260'],
    [bp(261, 90), 'The top number (systolic) must be 50 to 260'],
    [bp(80, 90), 'The top number must be bigger than the bottom number'],
    [sugar(19, 'random'), 'Blood sugar must be 20 to 600'],
    [sugar(601, 'random'), 'Blood sugar must be 20 to 600'],
    [{ type: 'weight', value: 70 }, 'Type must be blood_pressure or blood_sugar'],
    [bp(120, 80, { measuredAt: new Date(Date.now() + 3600 * 1000).toISOString() }), 'The reading cannot be in the future'],
  ])('invalid %o -> 400 "%s"', async (body, message) => {
    const res = await post(elderly.token, body);
    expect(res.status).toBe(400);
    expect(JSON.stringify(res.body.error)).toContain(message);
  });

  test('"latest" is the last one measured, even if an older reading is entered afterwards', async () => {
    const e = await registerAndLogin('elderly');
    await post(e.token, bp(150, 95));
    await post(e.token, bp(120, 80, { measuredAt: new Date(Date.now() - 2 * 86400 * 1000).toISOString() }));
    const { body } = await request(app).get('/api/vitals/readings').set(auth(e.token));
    expect(body.latest.bloodPressure).toMatchObject({ systolic: 150, status: 'high' });
    expect(body.readings.map((r) => r.systolic)).toEqual([150, 120]);
  });

  test('a reading can be removed by someone who may see it', async () => {
    const { body } = await post(elderly.token, sugar(110, 'after_meal'));
    const other = await registerAndLogin('elderly');
    expect((await request(app).delete(`/api/vitals/readings/${body.reading.readingId}`).set(auth(other.token))).status).toBe(403);
    expect((await request(app).delete(`/api/vitals/readings/${body.reading.readingId}`).set(auth(elderly.token))).status).toBe(200);
  });
});
