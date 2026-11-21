// UC018 Link to Elderly User, UC024 Respond to Link Request (CR-08), UC008 View Elderly Updates, UC020 Monitor Requests.
const { request, app, resetDb, registerAndLogin, auth, pool, adminToken } = require('../helpers/testUtils');
const { approvedCaregiver, acceptedRequest, notificationsOf } = require('../helpers/careSetup');

beforeAll(resetDb);
afterAll(() => pool.end());

const ask = (token, identifier, relationship = 'Daughter') => request(app).post('/api/links').set(auth(token)).send({ identifier, relationship });
const answer = (token, linkId, decision) => request(app).post(`/api/links/${linkId}/answer`).set(auth(token)).send({ decision });

describe('UC018 / UC024 family linking', () => {
  let elderly; let family;
  beforeAll(async () => {
    elderly = await registerAndLogin('elderly');
    family = await registerAndLogin('family');
  });

  test('TC016_01 family member asks by username -> pending, the elderly user is asked', async () => {
    const res = await ask(family.token, elderly.user.username);
    expect(res.status).toBe(201);
    expect(res.body.link).toMatchObject({ status: 'pending', relationship: 'Daughter', person: { name: elderly.user.name, phoneNumber: null } });
    const [n] = await notificationsOf(elderly.user.userId, 'link_request');
    expect(n.message).toBe(`${family.user.name} (Daughter) would like to follow your care. Please accept or decline.`);
  });

  test('asking again while waiting -> 409; nothing is shared before the answer', async () => {
    const again = await ask(family.token, elderly.user.email);
    expect(again.status).toBe(409);
    expect(again.body.error.message).toBe(`Your request is already waiting for ${elderly.user.name}'s answer`);
    const blocked = await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(family.token));
    expect(blocked.status).toBe(404);
  });

  test('UC024 the elderly user sees the request and accepts -> family told, phone shared, chat contact', async () => {
    const list = await request(app).get('/api/links').set(auth(elderly.token));
    const link = list.body.links[0];
    expect(link).toMatchObject({ status: 'pending', person: { name: family.user.name } });
    const res = await answer(elderly.token, link.linkId, 'approved');
    expect(res.status).toBe(200);
    expect(res.body.message).toBe(`${family.user.name} can now follow your care`);
    const [n] = await notificationsOf(family.user.userId, 'link_update');
    expect(n.title).toBe('Link accepted');
    const mine = await request(app).get('/api/links').set(auth(family.token));
    expect(mine.body.links[0].person.phoneNumber).toBe(elderly.user.phoneNumber);
    const contacts = await request(app).get('/api/chat/contacts').set(auth(elderly.token));
    expect(contacts.body.contacts.map((c) => c.relation)).toContain('Family (Daughter)');
    expect((await answer(elderly.token, link.linkId, 'rejected')).status).toBe(409); // already answered
  });

  test('AF1 already linked -> 409 "already linked"', async () => {
    const res = await ask(family.token, elderly.user.phoneNumber);
    expect(res.status).toBe(409);
    expect(res.body.error.code).toBe('ALREADY_LINKED');
  });

  test('EF1 not found: unknown user, a caregiver or a deactivated elderly user -> the same 404', async () => {
    const caregiver = await approvedCaregiver();
    const inactive = await registerAndLogin('elderly');
    await pool.query('UPDATE users SET is_active = 0 WHERE user_id = ?', [inactive.user.userId]);
    for (const who of ['nobody.here', caregiver.user.username, inactive.user.email]) {
      const res = await ask(family.token, who);
      expect(res.status).toBe(404);
      expect(res.body.error.message).toBe('No elderly user was found with that email, phone number or username');
    }
  });

  test('a declined request can be sent again; only a family member can ask; relationship is required', async () => {
    const other = await registerAndLogin('elderly');
    const first = await ask(family.token, other.user.username, 'Son');
    expect((await answer(other.token, first.body.link.linkId, 'rejected')).status).toBe(200);
    const [n] = (await notificationsOf(family.user.userId, 'link_update')).slice(-1);
    expect(n.title).toBe('Link declined');
    const listOther = await request(app).get('/api/links').set(auth(other.token));
    expect(listOther.body.links).toEqual([]); // declined requests are not shown to the elderly user
    expect((await ask(family.token, other.user.username, 'Son')).status).toBe(201);
    expect((await ask(other.token, elderly.user.username)).status).toBe(403);
    const bad = await ask(family.token, elderly.user.username, '');
    expect(bad.status).toBe(400);
  });

  test("someone else cannot answer or remove a link -> 404; removing ends access and tells the other side", async () => {
    const stranger = await registerAndLogin('elderly');
    const { body: { links: [link] } } = await request(app).get('/api/links').set(auth(elderly.token));
    expect((await answer(stranger.token, link.linkId, 'approved')).status).toBe(404);
    expect((await request(app).delete(`/api/links/${link.linkId}`).set(auth(stranger.token))).status).toBe(404);
    expect((await request(app).delete(`/api/links/${link.linkId}`).set(auth(elderly.token))).status).toBe(200);
    const [n] = (await notificationsOf(family.user.userId, 'link_update')).slice(-1);
    expect(n.message).toBe(`${elderly.user.name} removed the family link.`);
    const gone = await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(family.token));
    expect(gone.status).toBe(404);
  });
});

describe('UC008 family dashboard', () => {
  let elderly; let family; let caregiver;
  beforeAll(async () => {
    elderly = await registerAndLogin('elderly');
    family = await registerAndLogin('family');
    caregiver = await approvedCaregiver();
    const { body } = await ask(family.token, elderly.user.username, 'Son');
    await answer(elderly.token, body.link.linkId, 'approved');
  });

  test('EF1 nothing happened yet -> empty updates, no next request, no alert', async () => {
    const res = await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(family.token));
    expect(res.status).toBe(200);
    expect(res.body).toMatchObject({ activeSos: null, nextRequest: null, updates: [], medicinesToday: { doses: 0, taken: 0, missed: 0 } });
    expect(res.body.elderly).toMatchObject({ name: elderly.user.name, relationship: 'Son', medicalNotes: 'Diabetes' });
  });

  test('NF3 requests, SOS and medicines appear as updates; summary shows the active alert and today\'s doses', async () => {
    const requestId = await acceptedRequest(elderly.user.userId, caregiver.user.userId, 'assigned');
    await request(app).post('/api/sos').set(auth(elderly.token)).send({});
    const med = await request(app).post('/api/medications').set(auth(elderly.token)).send({ name: 'Aspirin', dosage: '100 mg', times: ['08:00', '20:00'] });
    const today = new Date(); today.setHours(8, 0, 0, 0);
    await request(app).post('/api/medications/logs').set(auth(elderly.token))
      .send({ scheduleId: med.body.medication.times[0].scheduleId, scheduledFor: today.toISOString(), status: 'taken' });

    const res = await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(family.token));
    expect(res.body.activeSos).not.toBeNull();
    expect(res.body.medicinesToday).toEqual({ doses: 2, taken: 1, missed: 0 });
    expect(res.body.nextRequest).toMatchObject({ requestId, statusLabel: 'Caregiver confirmed', caregiverName: caregiver.user.name });
    expect(res.body.updates.map((u) => u.kind).sort()).toEqual(['medication', 'request', 'sos']);
    expect(res.body.updates.find((u) => u.kind === 'medication')).toMatchObject({ title: 'Aspirin (100 mg)', statusLabel: 'Taken', detail: 'Dose of 08:00' });

    // NF5-6: the family member can open the request details (read only)
    const detail = await request(app).get(`/api/requests/${requestId}`).set(auth(family.token));
    expect(detail.status).toBe(200);
    expect((await request(app).post(`/api/requests/${requestId}/cancel`).set(auth(family.token))).status).toBe(403);
  });

  test('another family member who is not linked -> 404; only family members use the dashboard', async () => {
    const other = await registerAndLogin('family');
    expect((await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(other.token))).status).toBe(404);
    expect((await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(elderly.token))).status).toBe(403);
  });
});

describe('UC020 admin monitors requests', () => {
  let admin;
  beforeAll(async () => { admin = await adminToken(); });

  test('all requests with counts per status; AF1 no filter = everything', async () => {
    const res = await request(app).get('/api/admin/requests').set(auth(admin));
    expect(res.status).toBe(200);
    expect(res.body.pagination.total).toBeGreaterThan(0);
    expect(res.body.counts).toMatchObject({ assigned: expect.any(Number), cancelled: expect.any(Number) });
    expect(res.body.requests[0]).toHaveProperty('elderly.name');
  });

  test('NF3 filter by status and type; search by name; BVA pageSize 100 ok, 101 refused', async () => {
    const assigned = await request(app).get('/api/admin/requests?status=assigned').set(auth(admin));
    expect(assigned.body.requests.every((r) => r.status === 'assigned')).toBe(true);
    expect(assigned.body.pagination.total).toBe(assigned.body.counts.assigned);
    const companion = await request(app).get('/api/admin/requests?requestType=companionship').set(auth(admin));
    expect(companion.body.requests).toEqual([]);
    const name = assigned.body.requests[0].elderly.name;
    const search = await request(app).get(`/api/admin/requests?search=${encodeURIComponent(name)}`).set(auth(admin));
    expect(search.body.requests.every((r) => r.elderly.name === name || r.caregiver?.name === name)).toBe(true);
    expect((await request(app).get('/api/admin/requests?pageSize=100').set(auth(admin))).status).toBe(200);
    expect((await request(app).get('/api/admin/requests?pageSize=101').set(auth(admin))).status).toBe(400);
    expect((await request(app).get('/api/admin/requests?status=lost').set(auth(admin))).status).toBe(400);
    // NF5-6 details
    const detail = await request(app).get(`/api/requests/${assigned.body.requests[0].requestId}`).set(auth(admin));
    expect(detail.status).toBe(200);
  });

  test('RBAC: other roles cannot monitor requests -> 403', async () => {
    const family = await registerAndLogin('family');
    expect((await request(app).get('/api/admin/requests').set(auth(family.token))).status).toBe(403);
  });
});

describe('CR-35 daily mood check-in', () => {
  let elderly; let family;
  beforeAll(async () => {
    elderly = await registerAndLogin('elderly');
    family = await registerAndLogin('family');
    const { body } = await ask(family.token, elderly.user.username, 'Daughter');
    await answer(elderly.token, body.link.linkId, 'approved');
  });
  const mood = (m, date = '2026-11-21') => request(app).post('/api/moods').set(auth(elderly.token)).send({ mood: m, date });

  test('no answer yet -> null; "good" is saved and the family is told', async () => {
    expect((await request(app).get('/api/moods/today?date=2026-11-21').set(auth(elderly.token))).body.checkin).toBeNull();
    const res = await mood('good');
    expect(res.status).toBe(200);
    expect(res.body.checkin).toMatchObject({ mood: 'good', date: '2026-11-21' });
    const [n] = await notificationsOf(family.user.userId, 'mood');
    expect(n.message).toBe(`${elderly.user.name} feels good today.`);
  });

  test('the same face again tells nobody; changing to "not well" sends an alert; one answer per day', async () => {
    await mood('good');
    expect(await notificationsOf(family.user.userId, 'mood')).toHaveLength(1);
    await mood('not_well');
    const [alert] = await notificationsOf(family.user.userId, 'mood_alert');
    expect(alert.title).toBe(`${elderly.user.name} is not feeling well`);
    const today = await request(app).get('/api/moods/today?date=2026-11-21').set(auth(elderly.token));
    expect(today.body.checkin.mood).toBe('not_well');
    const dash = await request(app).get(`/api/family/elderly/${elderly.user.userId}/overview`).set(auth(family.token));
    expect(dash.body.mood).toMatchObject({ mood: 'not_well', date: '2026-11-21' });
  });

  test('invalid mood or date -> 400; only elderly users check in -> 403', async () => {
    expect((await mood('great')).status).toBe(400);
    expect((await mood('good', '21/11/2026')).status).toBe(400);
    expect((await request(app).post('/api/moods').set(auth(family.token)).send({ mood: 'good', date: '2026-11-21' })).status).toBe(403);
  });
});
