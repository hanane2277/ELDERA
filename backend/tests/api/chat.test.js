// UC011 Chat (CR-09): contact rules, REST history, real-time delivery over Socket.IO, device tokens, notifications.
const http = require('http');
const { io: connect } = require('socket.io-client');
const { request, app, resetDb, registerAndLogin, auth, adminToken, pool } = require('../helpers/testUtils');
const { approvedCaregiver, linkFamily, acceptedRequest } = require('../helpers/careSetup');
const { attachSocketServer } = require('../../src/realtime/socket');
const hub = require('../../src/realtime/hub');

let elderly; let family; let caregiver; let otherCaregiver; let stranger;

afterAll(() => pool.end());

beforeAll(async () => {
  await resetDb();
  elderly = await registerAndLogin('elderly');
  family = await registerAndLogin('family');
  caregiver = await approvedCaregiver();
  otherCaregiver = await approvedCaregiver();
  stranger = await registerAndLogin('elderly');
  await linkFamily(family.user.userId, elderly.user.userId, 'approved', 'Son');
  await acceptedRequest(elderly.user.userId, caregiver.user.userId, 'completed'); // had a request -> still a contact
  await acceptedRequest(stranger.user.userId, otherCaregiver.user.userId, 'assigned');
});

const send = (from, to, content) => request(app).post(`/api/chat/${to.user.userId}/messages`).set(auth(from.token)).send({ content });

describe('CR-09 who can chat with whom', () => {
  test('elderly sees family and their caregiver', async () => {
    const res = await request(app).get('/api/chat/contacts').set(auth(elderly.token));
    expect(res.body.contacts.map((c) => [c.name, c.relation])).toEqual(expect.arrayContaining([
      [family.user.name, 'Family (Son)'], [caregiver.user.name, 'Your caregiver'],
    ]));
    expect(res.body.contacts).toHaveLength(2);
  });

  test('family sees the elderly user and her caregiver; caregiver sees the elderly user and the family', async () => {
    const f = await request(app).get('/api/chat/contacts').set(auth(family.token));
    expect(f.body.contacts.map((c) => c.relation).sort()).toEqual([`Caregiver of ${elderly.user.name}`, 'Your relative']);
    const c = await request(app).get('/api/chat/contacts').set(auth(caregiver.token));
    expect(c.body.contacts.map((x) => x.relation).sort()).toEqual([`Family of ${elderly.user.name}`, 'You care for them']);
  });

  test('a stranger cannot be written to -> 403; admin has no chat -> 403', async () => {
    const res = await send(elderly, otherCaregiver, 'Hello');
    expect(res.status).toBe(403);
    expect(res.body.error.message).toBe('You can only chat with your family, your caregivers or the people you care for');
    expect((await request(app).get('/api/chat/contacts').set(auth(await adminToken()))).status).toBe(403);
  });
});

describe('UC011 messages over REST', () => {
  test('send, unread count, history marks as read, empty and too long messages are refused', async () => {
    expect((await send(elderly, family, 'Good morning dear')).status).toBe(201);
    await send(elderly, family, 'Can you call me later?');
    const list = await request(app).get('/api/chat/contacts').set(auth(family.token));
    const me = list.body.contacts.find((c) => c.userId === elderly.user.userId);
    expect(me).toMatchObject({ unread: 2, lastMessage: 'Can you call me later?', lastFromMe: false });
    // contacts with messages come first
    expect(list.body.contacts[0].userId).toBe(elderly.user.userId);

    const h = await request(app).get(`/api/chat/${elderly.user.userId}/messages`).set(auth(family.token));
    expect(h.body.messages.map((m) => m.content)).toEqual(['Good morning dear', 'Can you call me later?']);
    const after = await request(app).get('/api/chat/contacts').set(auth(family.token));
    expect(after.body.contacts.find((c) => c.userId === elderly.user.userId).unread).toBe(0);

    expect((await send(family, elderly, '   ')).body.error.message).toBe('Please write a message');
    expect((await send(family, elderly, 'x'.repeat(1001))).status).toBe(400);
    expect((await send(family, elderly, 'x'.repeat(1000))).status).toBe(201); // BVA: 1000 is allowed
  });

  test('paging with ?before= returns older messages', async () => {
    const all = await request(app).get(`/api/chat/${family.user.userId}/messages`).set(auth(elderly.token));
    const lastId = all.body.messages.at(-1).messageId;
    const older = await request(app).get(`/api/chat/${family.user.userId}/messages?before=${lastId}&limit=1`).set(auth(elderly.token));
    expect(older.body.messages).toHaveLength(1);
    expect(older.body.messages[0].messageId).toBeLessThan(lastId);
  });
});

describe('Real time (Socket.IO)', () => {
  let server; let url; const sockets = [];
  const open = (token) => new Promise((resolve, reject) => {
    const s = connect(url, { auth: { token }, transports: ['websocket'], forceNew: true, reconnection: false });
    sockets.push(s);
    s.on('connect', () => resolve(s));
    s.on('connect_error', reject);
  });
  const next = (socket, event) => new Promise((resolve) => socket.once(event, resolve));

  beforeAll(async () => {
    server = http.createServer(app);
    attachSocketServer(server);
    await new Promise((r) => server.listen(0, '127.0.0.1', r));
    url = `http://127.0.0.1:${server.address().port}`;
  });
  afterAll(async () => {
    sockets.forEach((s) => s.close());
    hub.detach();
    await new Promise((r) => server.close(r));
  });

  test('a wrong token is refused', async () => {
    await expect(open('not-a-token')).rejects.toThrow('UNAUTHORIZED');
  });

  test('chat:send reaches the other person at once, with a notification; the sender gets an ack', async () => {
    const me = await open(elderly.token);
    const them = await open(caregiver.token);
    const gotMessage = next(them, 'chat:message');
    const gotNotification = next(them, 'notification');
    const ack = await me.emitWithAck('chat:send', { to: caregiver.user.userId, content: 'Thank you for today' });
    expect(ack.ok).toBe(true);
    expect((await gotMessage).content).toBe('Thank you for today');
    expect(await gotNotification).toMatchObject({ type: 'chat', title: elderly.user.name, relatedId: elderly.user.userId });
    expect(hub.isOnline(caregiver.user.userId)).toBe(true);
  });

  test('chat:send to a stranger -> ack with the error; stored notifications arrive live too', async () => {
    const me = await open(elderly.token);
    const ack = await me.emitWithAck('chat:send', { to: otherCaregiver.user.userId, content: 'Hi' });
    expect(ack).toEqual({ ok: false, error: 'You can only chat with your family, your caregivers or the people you care for' });
    const fam = await open(family.token);
    const live = next(fam, 'notification');
    await request(app).post('/api/sos').set(auth(elderly.token)).send({});
    expect(await live).toMatchObject({ type: 'sos', title: `Emergency: ${elderly.user.name} needs help` });
  });
});

describe('UC017 notification list and device tokens', () => {
  test('unread count, mark all read', async () => {
    const n = await request(app).get('/api/users/me/notifications/unread-count').set(auth(family.token));
    expect(n.body.unread).toBeGreaterThan(0);
    await request(app).post('/api/users/me/notifications/read').set(auth(family.token));
    const after = await request(app).get('/api/users/me/notifications').set(auth(family.token));
    expect(after.body.unread).toBe(0);
    expect(after.body.notifications.every((x) => x.isRead)).toBe(true);
  });

  test('register a device token (same token moves to the new account), remove it, invalid token -> 400', async () => {
    const token = 'fcm-test-token-0123456789abcdef';
    expect((await request(app).post('/api/users/me/devices').set(auth(elderly.token)).send({ token })).status).toBe(200);
    expect((await request(app).post('/api/users/me/devices').set(auth(family.token)).send({ token })).status).toBe(200);
    const [[row]] = await pool.query('SELECT user_id FROM device_token WHERE fcm_token = ?', [token]);
    expect(row.user_id).toBe(family.user.userId);
    expect((await request(app).delete('/api/users/me/devices').set(auth(family.token)).send({ token })).status).toBe(200);
    expect((await request(app).post('/api/users/me/devices').set(auth(family.token)).send({ token: 'short' })).status).toBe(400);
  });
});
