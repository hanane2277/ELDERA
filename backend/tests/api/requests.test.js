// API tests for Sprint 2: UC005, UC006, UC007, UC009, UC012, UC013, UC021, UC022, CR-01 to CR-04.
const { app, pool, request, resetDb, registerAndLogin, auth } = require('../helpers/testUtils');
const requestsService = require('../../src/modules/requests/requests.service');

const CENTRE = { lat: 35.5617, lng: 45.4329 };
const north = (km) => CENTRE.lat + km / 111.195;

beforeEach(resetDb);
afterAll(() => pool.end());

/** An approved, available caregiver `km` north of the centre. */
async function caregiver({ km = 1, rating = null, years = 5, available = true } = {}) {
  const { user, token } = await registerAndLogin('caregiver', { experienceYears: years });
  await pool.query(
    "UPDATE users SET approval_status = 'approved', is_available = ?, latitude = ?, longitude = ?, rating_avg = ? WHERE user_id = ?",
    [available ? 1 : 0, north(km), CENTRE.lng, rating, user.userId],
  );
  return { ...user, token };
}

const inHours = (h) => new Date(Date.now() + h * 3600 * 1000).toISOString();
const serviceBody = (over = {}) => ({
  requestType: 'service', serviceCategory: 'home_cleaning', scheduledAt: inHours(24), durationMinutes: 60,
  address: '12 Rose Street', latitude: CENTRE.lat, longitude: CENTRE.lng, description: 'Kitchen and living room', ...over,
});
const post = (path, token, body) => request(app).post(`/api/requests${path}`).set(auth(token)).send(body);
const get = (path, token) => request(app).get(`/api/requests${path}`).set(auth(token));

async function newRequest(elderlyToken, body = serviceBody()) {
  const res = await post('', elderlyToken, body);
  expect(res.status).toBe(201);
  return res.body;
}

describe('UC005 / UC006 create request + UC007 recommendation', () => {
  test('TC004_01 service request returns the ranked Top-5 (status pending)', async () => {
    const { token } = await registerAndLogin('elderly');
    const near = await caregiver({ km: 0.5, rating: 4.8, years: 12 });
    const far = await caregiver({ km: 8, rating: 3, years: 1 });
    const body = await newRequest(token);
    expect(body.request.status).toBe('pending');
    expect(body.recommendations.map((r) => r.caregiverId)).toEqual([near.userId, far.userId]);
    expect(body.recommendations[0]).toMatchObject({ rank: 1, offerStatus: 'waiting' });
    expect(body.recommendations[0].score).toBeGreaterThan(body.recommendations[1].score);
  });

  test('TC005_01 companionship request with an activity', async () => {
    const { token } = await registerAndLogin('elderly');
    await caregiver();
    const body = await newRequest(token, serviceBody({ requestType: 'companionship', serviceCategory: undefined, activity: 'Walk in the park' }));
    expect(body.request).toMatchObject({ requestType: 'companionship', activity: 'Walk in the park' });
    expect(body.recommendations).toHaveLength(1);
  });

  test('hard filters: unavailable, unapproved, too far and busy caregivers are left out', async () => {
    const { token } = await registerAndLogin('elderly');
    const ok = await caregiver({ km: 2 });
    await caregiver({ km: 2, available: false });
    await caregiver({ km: 12 });
    const pending = await caregiver({ km: 1 });
    await pool.query("UPDATE users SET approval_status = 'pending' WHERE user_id = ?", [pending.userId]);
    // a caregiver already assigned to an overlapping request
    const busy = await caregiver({ km: 1 });
    const { user: other } = await registerAndLogin('elderly');
    await pool.query(
      `INSERT INTO service_request (elderly_id, caregiver_id, request_type, service_category, scheduled_at, duration_minutes, address, latitude, longitude, status)
       VALUES (?, ?, 'service', 'home_cleaning', ?, 120, 'x', 0, 0, 'assigned')`,
      [other.userId, busy.userId, new Date(Date.now() + 23.5 * 3600 * 1000)],
    );
    const body = await newRequest(token);
    expect(body.recommendations.map((r) => r.caregiverId)).toEqual([ok.userId]);
  });

  test('TC006_02 no caregiver in range -> empty list and a clear message (UC007 AF1)', async () => {
    const { token } = await registerAndLogin('elderly');
    await caregiver({ km: 30 });
    const body = await newRequest(token);
    expect(body.recommendations).toEqual([]);
    expect(body.message).toMatch(/No caregivers are available/);
  });

  test.each([
    [{ serviceCategory: 'gardening' }, 'serviceCategory'],
    [{ scheduledAt: new Date(Date.now() - 3600 * 1000).toISOString() }, 'scheduledAt'],
    [{ scheduledAt: inHours(24 * 61) }, 'scheduledAt'],
    [{ durationMinutes: 10 }, 'durationMinutes'],
    [{ durationMinutes: 721 }, 'durationMinutes'],
    [{ latitude: undefined, longitude: undefined }, 'latitude'],
    [{ address: '' }, 'address'],
  ])('TC005_02 invalid input %p -> 400 on %s', async (over, field) => {
    const { token } = await registerAndLogin('elderly');
    const res = await post('', token, serviceBody(over));
    expect(res.status).toBe(400);
    expect(res.body.error.details.map((d) => d.field)).toContain(field);
  });

  test('companionship without an activity -> 400', async () => {
    const { token } = await registerAndLogin('elderly');
    const res = await post('', token, serviceBody({ requestType: 'companionship', serviceCategory: undefined }));
    expect(res.status).toBe(400);
  });

  test('only elderly users can create requests (RBAC) -> 403', async () => {
    const cg = await caregiver();
    expect((await post('', cg.token, serviceBody())).status).toBe(403);
  });

  test('search again finds a caregiver who became available later', async () => {
    const { token } = await registerAndLogin('elderly');
    const body = await newRequest(token);
    expect(body.recommendations).toEqual([]);
    const cg = await caregiver({ km: 1 });
    const res = await post(`/${body.request.requestId}/recommendations`, token);
    expect(res.status).toBe(200);
    expect(res.body.recommendations.map((r) => r.caregiverId)).toEqual([cg.userId]);
  });
});

describe('UC005 select + UC009 accept / decline + CR-02 forwarding', () => {
  async function setup() {
    const elderly = await registerAndLogin('elderly');
    const a = await caregiver({ km: 0.5, rating: 5, years: 15 });
    const b = await caregiver({ km: 2, rating: 4, years: 5 });
    const c = await caregiver({ km: 5, rating: 3, years: 2 });
    const { request: r } = await newRequest(elderly.token);
    return { elderly, a, b, c, id: r.requestId };
  }

  test('selecting a caregiver -> recommended and offered to that caregiver only (CR-01)', async () => {
    const { elderly, a, b, id } = await setup();
    const res = await post(`/${id}/select`, elderly.token, { caregiverId: b.userId });
    expect(res.status).toBe(200);
    expect(res.body.request.status).toBe('recommended');
    expect((await get('/offers', b.token)).body.requests.map((r) => r.requestId)).toEqual([id]);
    expect((await get('/offers', a.token)).body.requests).toEqual([]);
    const detail = (await get(`/${id}`, b.token)).body.request;
    expect(detail.offer).toMatchObject({ distanceKm: expect.any(Number), respondBy: expect.any(String) });
  });

  test('TC008_01 accept -> assigned, elderly is notified and sees the phone number', async () => {
    const { elderly, a, id } = await setup();
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    const res = await post(`/${id}/accept`, a.token);
    expect(res.status).toBe(200);
    expect(res.body.request.status).toBe('assigned');
    const detail = (await get(`/${id}`, elderly.token)).body.request;
    expect(detail.caregiver).toMatchObject({ userId: a.userId, phoneNumber: expect.any(String) });
    const notes = (await request(app).get('/api/users/me/notifications').set(auth(elderly.token))).body.notifications;
    expect(notes[0].title).toBe('Caregiver confirmed');
  });

  test('TC008_02 decline -> automatically offered to the next caregiver in rank order', async () => {
    const { elderly, a, b, id } = await setup();
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    expect((await post(`/${id}/decline`, a.token)).status).toBe(200);
    expect((await get('/offers', b.token)).body.requests.map((r) => r.requestId)).toEqual([id]);
    const recs = (await get(`/${id}/recommendations`, elderly.token)).body.recommendations;
    expect(recs.map((r) => r.offerStatus)).toEqual(['declined', 'offered', 'waiting']);
    const notes = (await request(app).get('/api/users/me/notifications').set(auth(elderly.token))).body.notifications;
    expect(notes[0].message).toMatch(/is not available, so we sent your request to/);
  });

  test('everybody declines -> back to pending with a "no caregiver" notification', async () => {
    const { elderly, a, b, c, id } = await setup();
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    await post(`/${id}/decline`, a.token);
    await post(`/${id}/decline`, b.token);
    await post(`/${id}/decline`, c.token);
    expect((await get(`/${id}`, elderly.token)).body.request.status).toBe('pending');
    const notes = (await request(app).get('/api/users/me/notifications').set(auth(elderly.token))).body.notifications;
    expect(notes[0].title).toBe('No caregiver available');
  });

  test('forwarding skips a caregiver who became unavailable', async () => {
    const { elderly, a, b, c, id } = await setup();
    await pool.query('UPDATE users SET is_available = 0 WHERE user_id = ?', [b.userId]);
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    await post(`/${id}/decline`, a.token);
    expect((await get('/offers', c.token)).body.requests).toHaveLength(1);
  });

  test('30-minute timeout -> offer expires and goes to the next caregiver', async () => {
    const { elderly, a, b, id } = await setup();
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    await pool.query("UPDATE caregiver_recommendation SET offered_at = UTC_TIMESTAMP() - INTERVAL 31 MINUTE WHERE caregiver_id = ?", [a.userId]);
    expect(await requestsService.expireStaleOffers()).toBe(1);
    expect((await get('/offers', a.token)).body.requests).toEqual([]);
    expect((await get('/offers', b.token)).body.requests).toHaveLength(1);
  });

  test('an offer younger than 30 minutes is not touched', async () => {
    const { elderly, a, id } = await setup();
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    expect(await requestsService.expireStaleOffers()).toBe(0);
  });

  test('a caregiver cannot accept a request that was not offered to them -> 404', async () => {
    const { elderly, a, b, id } = await setup();
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    expect((await post(`/${id}/accept`, b.token)).status).toBe(404);
  });

  test('choosing someone outside the Top-5 -> 400; choosing twice -> 409', async () => {
    const { elderly, a, b, id } = await setup();
    const outsider = await caregiver({ km: 40 });
    expect((await post(`/${id}/select`, elderly.token, { caregiverId: outsider.userId })).status).toBe(400);
    await post(`/${id}/select`, elderly.token, { caregiverId: a.userId });
    expect((await post(`/${id}/select`, elderly.token, { caregiverId: b.userId })).status).toBe(409);
  });

  test('a pending (not yet approved) caregiver cannot see offers -> 403', async () => {
    const { token } = await registerAndLogin('caregiver');
    expect((await get('/offers', token)).status).toBe(403);
  });
});

describe('UC013 cancel (CR-03), UC021 progress, UC022 rating', () => {
  async function assigned() {
    const elderly = await registerAndLogin('elderly');
    const cg = await caregiver({ km: 1 });
    const { request: r } = await newRequest(elderly.token);
    await post(`/${r.requestId}/select`, elderly.token, { caregiverId: cg.userId });
    await post(`/${r.requestId}/accept`, cg.token);
    return { elderly, cg, id: r.requestId };
  }

  test('TC012_01 cancel a pending request', async () => {
    const elderly = await registerAndLogin('elderly');
    const { request: r } = await newRequest(elderly.token);
    const res = await post(`/${r.requestId}/cancel`, elderly.token);
    expect(res.status).toBe(200);
    expect(res.body.request.status).toBe('cancelled');
  });

  test('cancel an assigned request -> the caregiver is notified', async () => {
    const { elderly, cg, id } = await assigned();
    expect((await post(`/${id}/cancel`, elderly.token)).status).toBe(200);
    const notes = (await request(app).get('/api/users/me/notifications').set(auth(cg.token))).body.notifications;
    expect(notes[0].title).toBe('Request cancelled');
  });

  test('cancel while offered -> the offer disappears from the caregiver list', async () => {
    const elderly = await registerAndLogin('elderly');
    const cg = await caregiver();
    const { request: r } = await newRequest(elderly.token);
    await post(`/${r.requestId}/select`, elderly.token, { caregiverId: cg.userId });
    await post(`/${r.requestId}/cancel`, elderly.token);
    expect((await get('/offers', cg.token)).body.requests).toEqual([]);
  });

  test('UC021 start then complete; TC012_02 a started or completed request cannot be cancelled', async () => {
    const { elderly, cg, id } = await assigned();
    expect((await post(`/${id}/complete`, cg.token)).status).toBe(409); // not started yet
    expect((await post(`/${id}/start`, cg.token)).body.request.status).toBe('in_progress');
    expect((await post(`/${id}/cancel`, elderly.token)).status).toBe(409);
    expect((await post(`/${id}/complete`, cg.token)).body.request.status).toBe('completed');
    expect((await post(`/${id}/cancel`, elderly.token)).status).toBe(409);
    const schedule = (await get('', cg.token)).body.requests;
    expect(schedule[0]).toMatchObject({ requestId: id, status: 'completed' });
  });

  test('another caregiver cannot start someone else\'s request -> 404', async () => {
    const { id } = await assigned();
    const other = await caregiver();
    expect((await post(`/${id}/start`, other.token)).status).toBe(404);
  });

  test('UC022 rate after completion updates the caregiver average; only once', async () => {
    const { elderly, cg, id } = await assigned();
    expect((await post(`/${id}/rating`, elderly.token, { stars: 5 })).status).toBe(409); // not completed
    await post(`/${id}/start`, cg.token);
    await post(`/${id}/complete`, cg.token);
    const res = await post(`/${id}/rating`, elderly.token, { stars: 4, comment: 'Very kind' });
    expect(res.status).toBe(200);
    expect(res.body.request.rating).toEqual({ stars: 4, comment: 'Very kind' });
    const [[u]] = await pool.query('SELECT rating_avg, rating_count FROM users WHERE user_id = ?', [cg.userId]);
    expect(u).toEqual({ rating_avg: 4, rating_count: 1 });
    expect((await post(`/${id}/rating`, elderly.token, { stars: 5 })).status).toBe(409);
  });

  test('CR-38 an approved family member can rate instead; one rating per request; others cannot', async () => {
    const { elderly, cg, id } = await assigned();
    const family = await registerAndLogin('family');
    const waiting = await registerAndLogin('family');
    await pool.query("INSERT INTO family_link (family_id, elderly_id, relationship, status) VALUES (?, ?, 'Daughter', 'approved'), (?, ?, 'Son', 'pending')",
      [family.user.userId, elderly.user.userId, waiting.user.userId, elderly.user.userId]);
    await post(`/${id}/start`, cg.token);
    await post(`/${id}/complete`, cg.token);
    expect((await post(`/${id}/rating`, waiting.token, { stars: 1 })).status).toBe(404); // link not accepted
    const res = await post(`/${id}/rating`, family.token, { stars: 5, comment: 'Mum was very happy' });
    expect(res.status).toBe(200);
    expect(res.body.request.rating).toEqual({ stars: 5, comment: 'Mum was very happy' });
    const [[n]] = await pool.query("SELECT message FROM notification WHERE user_id = ? AND type = 'rating'", [cg.userId]);
    expect(n.message).toBe(`${family.user.name} (${elderly.user.name}'s family) rated your service 5 out of 5.`);
    const again = await post(`/${id}/rating`, elderly.token, { stars: 2 });
    expect(again.status).toBe(409);
    expect(again.body.error.message).toBe('This service has already been rated');
    expect((await post(`/${id}/rating`, cg.token, { stars: 5 })).status).toBe(403);
  });

  test.each([[0], [6], [3.5]])('rating of %p stars -> 400', async (stars) => {
    const { elderly, id } = await assigned();
    expect((await post(`/${id}/rating`, elderly.token, { stars })).status).toBe(400);
  });

  test('UC012 an elderly user sees only their own requests', async () => {
    const one = await registerAndLogin('elderly');
    const two = await registerAndLogin('elderly');
    const { request: r } = await newRequest(one.token);
    expect((await get('', one.token)).body.requests.map((x) => x.requestId)).toEqual([r.requestId]);
    expect((await get('', two.token)).body.requests).toEqual([]);
    expect((await get(`/${r.requestId}`, two.token)).status).toBe(404);
  });
});

describe('Caregiver availability', () => {
  test('turning on without any location -> 400; with GPS -> 200', async () => {
    const { user, token } = await registerAndLogin('caregiver');
    await pool.query("UPDATE users SET approval_status = 'approved', latitude = NULL, longitude = NULL WHERE user_id = ?", [user.userId]);
    const put = (body) => request(app).put('/api/caregivers/me/availability').set(auth(token)).send(body);
    expect((await put({ isAvailable: true })).status).toBe(400);
    const res = await put({ isAvailable: true, latitude: CENTRE.lat, longitude: CENTRE.lng });
    expect(res.status).toBe(200);
    expect(res.body.user).toMatchObject({ isAvailable: true, latitude: CENTRE.lat });
    expect((await put({ isAvailable: false })).body.user.isAvailable).toBe(false);
  });

  test('a caregiver waiting for approval cannot switch availability -> 403', async () => {
    const { token } = await registerAndLogin('caregiver');
    const res = await request(app).put('/api/caregivers/me/availability').set(auth(token)).send({ isAvailable: true });
    expect(res.status).toBe(403);
  });
});
