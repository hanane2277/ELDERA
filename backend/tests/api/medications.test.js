// UC023 Manage Medication + UC004 dose log (CR-07): who may manage, validation, schedule edits, missed doses.
const { request, app, resetDb, registerAndLogin, auth, pool } = require('../helpers/testUtils');
const { approvedCaregiver, linkFamily, acceptedRequest, notificationsOf } = require('../helpers/careSetup');

const METFORMIN = { name: 'Metformin', dosage: '500 mg', instructions: 'Take with food', times: ['20:00', '08:00'] };

beforeAll(resetDb);
afterAll(() => pool.end());

describe('UC023 manage medicines', () => {
  let elderly; let family; let caregiver; let stranger;

  beforeAll(async () => {
    elderly = await registerAndLogin('elderly');
    family = await registerAndLogin('family');
    caregiver = await approvedCaregiver();
    stranger = await approvedCaregiver();
    await linkFamily(family.user.userId, elderly.user.userId);
    await acceptedRequest(elderly.user.userId, caregiver.user.userId, 'in_progress');
  });

  test('TC003_01 the elderly user adds a medicine with two times -> 201, times sorted', async () => {
    const res = await request(app).post('/api/medications').set(auth(elderly.token)).send(METFORMIN);
    expect(res.status).toBe(201);
    expect(res.body.medication).toMatchObject({ name: 'Metformin', dosage: '500 mg', instructions: 'Take with food', addedBy: elderly.user.name });
    expect(res.body.medication.times.map((t) => t.time)).toEqual(['08:00', '20:00']);
    // own changes do not create a notification for yourself
    expect(await notificationsOf(elderly.user.userId, 'medication')).toHaveLength(0);
  });

  test('family member adds for the elderly user -> the elderly user is told', async () => {
    const res = await request(app).post('/api/medications').set(auth(family.token))
      .send({ elderlyId: elderly.user.userId, name: 'Aspirin', dosage: '100 mg', times: ['09:30'] });
    expect(res.status).toBe(201);
    const [n] = await notificationsOf(elderly.user.userId, 'medication');
    expect(n.message).toBe(`${family.user.name} added Aspirin (100 mg) at 09:30. Your phone will remind you.`);
  });

  test('caregiver with an active request can see the list; a caregiver without one gets 403', async () => {
    const res = await request(app).get(`/api/medications?elderlyId=${elderly.user.userId}`).set(auth(caregiver.token));
    expect(res.status).toBe(200);
    expect(res.body.medications.map((m) => m.name)).toEqual(['Metformin', 'Aspirin']);
    const no = await request(app).get(`/api/medications?elderlyId=${elderly.user.userId}`).set(auth(stranger.token));
    expect(no.status).toBe(403);
  });

  test('family / caregiver must say whose medicines -> 400 without elderlyId', async () => {
    const res = await request(app).get('/api/medications').set(auth(family.token));
    expect(res.status).toBe(400);
    expect(res.body.error.message).toBe('Please choose the elderly user (elderlyId)');
  });

  test.each([
    [{ ...METFORMIN, times: [] }, 'Please add at least one time'],
    [{ ...METFORMIN, times: ['8:00'] }, 'Time must look like 08:00 (24-hour clock)'],
    [{ ...METFORMIN, times: ['24:00'] }, 'Time must look like 08:00 (24-hour clock)'],
    [{ ...METFORMIN, times: ['08:00', '08:00'] }, 'The same time is added twice'],
    [{ ...METFORMIN, times: ['01:00', '02:00', '03:00', '04:00', '05:00', '06:00', '07:00'] }, 'At most 6 times a day'],
    [{ ...METFORMIN, name: 'M' }, 'Medicine name must be at least 2 characters'],
    [{ ...METFORMIN, dosage: '' }, 'Dosage is required'],
  ])('invalid medicine %# -> 400 "%s"', async (body, message) => {
    const res = await request(app).post('/api/medications').set(auth(elderly.token)).send(body);
    expect(res.status).toBe(400);
    expect(res.body.error.message).toBe(message);
  });

  test('edit keeps the schedule of a time that stays, removes a dropped time; delete hides the medicine', async () => {
    const { body: { medications: [met] } } = await request(app).get('/api/medications').set(auth(elderly.token));
    const morning = met.times.find((t) => t.time === '08:00').scheduleId;
    const res = await request(app).put(`/api/medications/${met.medicationId}`).set(auth(caregiver.token))
      .send({ name: 'Metformin', dosage: '850 mg', times: ['08:00', '14:00'] });
    expect(res.status).toBe(200);
    expect(res.body.medication.dosage).toBe('850 mg');
    expect(res.body.medication.times.find((t) => t.time === '08:00').scheduleId).toBe(morning);
    expect(res.body.medication.times.map((t) => t.time)).toEqual(['08:00', '14:00']);
    expect((await request(app).delete(`/api/medications/${met.medicationId}`).set(auth(elderly.token))).status).toBe(200);
    const after = await request(app).get('/api/medications').set(auth(elderly.token));
    expect(after.body.medications.map((m) => m.name)).toEqual(['Aspirin']);
    expect((await request(app).delete(`/api/medications/${met.medicationId}`).set(auth(elderly.token))).status).toBe(404);
  });
});

describe('UC004 dose log and missed-dose escalation', () => {
  let elderly; let family; let scheduleId;
  const at = '2026-11-20T05:00:00.000Z';

  beforeAll(async () => {
    elderly = await registerAndLogin('elderly');
    family = await registerAndLogin('family');
    await linkFamily(family.user.userId, elderly.user.userId);
    const res = await request(app).post('/api/medications').set(auth(elderly.token)).send({ name: 'Amlodipine', dosage: '5 mg', times: ['08:00'] });
    scheduleId = res.body.medication.times[0].scheduleId;
  });

  const log = (body) => request(app).post('/api/medications/logs').set(auth(elderly.token)).send({ scheduleId, scheduledFor: at, ...body });

  test('TC003_02 second reminder ignored -> "missed" saved and the family is told once', async () => {
    const res = await log({ status: 'missed', reminderCount: 2, snoozeCount: 0 });
    expect(res.status).toBe(200);
    expect(res.body.log).toMatchObject({ status: 'missed', reminderCount: 2 });
    await log({ status: 'missed', reminderCount: 2 }); // phone syncs the same dose again
    const told = await notificationsOf(family.user.userId, 'medication_missed');
    expect(told).toHaveLength(1);
    expect(told[0].message).toBe(`${elderly.user.name} did not confirm taking Amlodipine (5 mg) at 08:00.`);
  });

  test('taken later wins over missed and gets an acknowledgement time; history shows it', async () => {
    const res = await log({ status: 'taken', reminderCount: 1, snoozeCount: 1 });
    expect(res.body.log.status).toBe('taken');
    expect(res.body.log.acknowledgedAt).not.toBeNull();
    const again = await log({ status: 'missed' });
    expect(again.body.log.status).toBe('taken');
    const h = await request(app).get(`/api/medications/history?elderlyId=${elderly.user.userId}&days=31`).set(auth(family.token));
    expect(h.body.history).toEqual([expect.objectContaining({ name: 'Amlodipine', time: '08:00', status: 'taken', snoozeCount: 1, reminderCount: 2 })]);
  });

  test('a dose time with milliseconds is saved and found again (no 500)', async () => {
    const res = await request(app).post('/api/medications/logs').set(auth(elderly.token))
      .send({ scheduleId, scheduledFor: '2026-11-19T05:00:00.789Z', status: 'missed' });
    expect(res.status).toBe(200);
    expect(res.body.log.status).toBe('missed');
  });

  test('only the elderly user logs doses; a schedule of someone else -> 404', async () => {
    expect((await request(app).post('/api/medications/logs').set(auth(family.token)).send({ scheduleId, scheduledFor: at, status: 'taken' })).status).toBe(403);
    const other = await registerAndLogin('elderly');
    const res = await request(app).post('/api/medications/logs').set(auth(other.token)).send({ scheduleId, scheduledFor: at, status: 'taken' });
    expect(res.status).toBe(404);
  });

  test('BVA days: 0 and 32 -> 400, 1 and 31 -> 200', async () => {
    for (const [days, status] of [[0, 400], [1, 200], [31, 200], [32, 400]]) {
      const res = await request(app).get(`/api/medications/history?days=${days}`).set(auth(elderly.token));
      expect(res.status).toBe(status);
    }
  });
});
