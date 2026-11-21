// UC003 Emergency SOS (CR-06): recipients, repeat press, cancel, resolve, access rules.
const { request, app, resetDb, registerAndLogin, auth, pool } = require('../helpers/testUtils');
const { CENTRE, approvedCaregiver, linkFamily, acceptedRequest, notificationsOf } = require('../helpers/careSetup');

const HERE = { latitude: CENTRE.lat, longitude: CENTRE.lng, address: '12 Rose Street' };
const raise = (token, body = HERE) => request(app).post('/api/sos').set(auth(token)).send(body);

beforeAll(resetDb);
afterAll(() => pool.end());

describe('UC003 raise SOS: who is told', () => {
  let elderly; let assigned; let nearby; let far; let unavailable; let family; let pendingFamily; let other;

  beforeAll(async () => {
    elderly = await registerAndLogin('elderly');
    assigned = await approvedCaregiver({ km: 50 });          // far away but working for her -> told
    nearby = await approvedCaregiver({ km: 2 });              // within 10 km and available -> told
    far = await approvedCaregiver({ km: 11 });                // outside 10 km -> not told
    unavailable = await approvedCaregiver({ km: 1, available: false });
    family = await registerAndLogin('family');
    pendingFamily = await registerAndLogin('family');
    other = await registerAndLogin('elderly');
    await acceptedRequest(elderly.user.userId, assigned.user.userId, 'assigned');
    await linkFamily(family.user.userId, elderly.user.userId, 'approved');
    await linkFamily(pendingFamily.user.userId, elderly.user.userId, 'pending');
  });

  test('CR-36 preview before holding the button: same people as the alert, nothing is sent or saved', async () => {
    const res = await request(app).get('/api/sos/preview').query({ latitude: CENTRE.lat, longitude: CENTRE.lng }).set(auth(elderly.token));
    expect(res.status).toBe(200);
    const ids = res.body.recipients.map((r) => r.userId).sort((a, b) => a - b);
    expect(ids).toEqual([assigned.user.userId, nearby.user.userId, family.user.userId].sort((a, b) => a - b));
    expect(res.body.recipients.find((r) => r.userId === nearby.user.userId).reason).toBe('caregiver nearby');
    expect((await request(app).get('/api/sos/active').set(auth(elderly.token))).body.alerts).toHaveLength(0);
    expect(await notificationsOf(family.user.userId, 'sos')).toHaveLength(0);
    // Without GPS (and no saved home position) nearby caregivers cannot be found.
    const noGps = await request(app).get('/api/sos/preview').set(auth(elderly.token));
    expect(noGps.body.recipients.map((r) => r.userId)).not.toContain(nearby.user.userId);
    expect((await request(app).get('/api/sos/preview').query({ latitude: 1 }).set(auth(elderly.token))).status).toBe(400);
    expect((await request(app).get('/api/sos/preview').set(auth(family.token))).status).toBe(403);
  });

  test('TC002_01 SOS with GPS -> 201, assigned caregiver, nearby caregiver and approved family are told', async () => {
    const res = await raise(elderly.token);
    expect(res.status).toBe(201);
    expect(res.body.alert).toMatchObject({ status: 'active', latitude: CENTRE.lat, longitude: CENTRE.lng, address: '12 Rose Street' });
    const ids = res.body.recipients.map((r) => r.userId).sort((a, b) => a - b);
    expect(ids).toEqual([assigned.user.userId, nearby.user.userId, family.user.userId].sort((a, b) => a - b));
    expect(res.body.recipients.find((r) => r.userId === assigned.user.userId).reason).toBe('your caregiver');
    expect(res.body.message).toBe('Help is on the way. We told 3 people.');
    const [n] = await notificationsOf(family.user.userId, 'sos');
    expect(n.title).toBe(`Emergency: ${elderly.user.name} needs help`);
    for (const u of [far, unavailable, pendingFamily, other]) expect(await notificationsOf(u.user.userId, 'sos')).toHaveLength(0);
  });

  test('pressing again while active -> 200 with the same alert, nobody is told twice', async () => {
    const first = await request(app).get('/api/sos/active').set(auth(elderly.token));
    const res = await raise(elderly.token);
    expect(res.status).toBe(200);
    expect(res.body.alreadyActive).toBe(true);
    expect(res.body.alert.alertId).toBe(first.body.alerts[0].alertId);
    expect(await notificationsOf(family.user.userId, 'sos')).toHaveLength(1);
  });

  test('a helper sees the alert with the phone number and medical notes; a stranger gets 404', async () => {
    const { body: { alerts: [a] } } = await request(app).get('/api/sos/active').set(auth(family.token));
    expect(a.elderly).toMatchObject({ name: elderly.user.name, phoneNumber: elderly.user.phoneNumber, medicalNotes: 'Diabetes' });
    const stranger = await request(app).get(`/api/sos/${a.alertId}`).set(auth(far.token));
    expect(stranger.status).toBe(404);
    const own = await request(app).get(`/api/sos/${a.alertId}`).set(auth(elderly.token));
    expect(own.body.recipients).toHaveLength(3);
  });

  test('the elderly user cannot resolve their own alert; a helper resolves it and everybody else is told', async () => {
    const { body: { alerts: [a] } } = await request(app).get('/api/sos/active').set(auth(elderly.token));
    expect((await request(app).post(`/api/sos/${a.alertId}/resolve`).set(auth(elderly.token))).status).toBe(403);
    const res = await request(app).post(`/api/sos/${a.alertId}/resolve`).set(auth(nearby.token));
    expect(res.status).toBe(200);
    expect(res.body.alert).toMatchObject({ status: 'resolved', resolvedBy: nearby.user.name });
    const [told] = await notificationsOf(elderly.user.userId, 'sos_update');
    expect(told.message).toBe(`${nearby.user.name} marked ${elderly.user.name}'s emergency as handled.`);
    expect(await notificationsOf(nearby.user.userId, 'sos_update')).toHaveLength(0);
    expect(await notificationsOf(family.user.userId, 'sos_update')).toHaveLength(1);
    // already closed
    expect((await request(app).post(`/api/sos/${a.alertId}/resolve`).set(auth(family.token))).status).toBe(409);
    expect((await request(app).get('/api/sos/active').set(auth(elderly.token))).body.alerts).toEqual([]);
  });
});

describe('UC003 AF2 cancel, and nobody to tell', () => {
  test('TC002_02 cancel (false alarm) -> cancelled, helpers are told "is safe"', async () => {
    const elderly = await registerAndLogin('elderly');
    const family = await registerAndLogin('family');
    await linkFamily(family.user.userId, elderly.user.userId);
    const { body } = await raise(elderly.token, {});
    const res = await request(app).post(`/api/sos/${body.alert.alertId}/cancel`).set(auth(elderly.token));
    expect(res.status).toBe(200);
    expect(res.body.alert.status).toBe('cancelled');
    const [n] = await notificationsOf(family.user.userId, 'sos_update');
    expect(n.message).toBe(`${elderly.user.name} cancelled the emergency alert and is safe.`);
    expect((await request(app).post(`/api/sos/${body.alert.alertId}/cancel`).set(auth(elderly.token))).status).toBe(409);
  });

  test('no GPS and no saved location, nobody linked -> alert saved, warning to call emergency services', async () => {
    await pool.query("UPDATE users SET is_available = 0 WHERE user_type = 'caregiver'");
    const elderly = await registerAndLogin('elderly');
    const res = await raise(elderly.token, {});
    expect(res.status).toBe(201);
    expect(res.body.recipients).toEqual([]);
    expect(res.body.alert.latitude).toBeNull();
    expect(res.body.message).toBe('We could not reach anyone. Please call emergency services or your emergency contact now.');
  });

  test('RBAC: only elderly users can raise SOS; latitude without longitude -> 400', async () => {
    const caregiver = await approvedCaregiver();
    expect((await raise(caregiver.token)).status).toBe(403);
    const elderly = await registerAndLogin('elderly');
    const bad = await raise(elderly.token, { latitude: 35.5 });
    expect(bad.status).toBe(400);
    expect(bad.body.error.message).toBe('Latitude and longitude must be provided together');
  });

  test("someone else's alert cannot be cancelled -> 404", async () => {
    const a = await registerAndLogin('elderly');
    const b = await registerAndLogin('elderly');
    const { body } = await raise(a.token, {});
    expect((await request(app).post(`/api/sos/${body.alert.alertId}/cancel`).set(auth(b.token))).status).toBe(404);
  });
});
