// Non-functional requirement tests (supervisor's review, 12 Dec 2026). Every number in the results table is MEASURED by
// running the real back end (Express + Socket.IO + MySQL, separate eldera_test database) on the development laptop.
// Writes docs/testing/NFR_RESULTS.md.
//   cd backend  &&  node tests/nfr/nfr.js
require('../helpers/testEnv');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const { io: connect } = require('socket.io-client');
const { app, resetDb, registerAndLogin, pool } = require('../helpers/testUtils');
const { CENTRE, approvedCaregiver, linkFamily } = require('../helpers/careSetup');
const { attachSocketServer } = require('../../src/realtime/socket');
const hub = require('../../src/realtime/hub');

const inHours = (h) => new Date(Date.now() + h * 3600 * 1000).toISOString();
const pct = (arr, p) => { const s = [...arr].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.ceil((p / 100) * s.length) - 1)]; };
const ms = (x) => `${x.toFixed(0)} ms`;
const stats = (t) => ({ n: t.length, mean: t.reduce((a, b) => a + b, 0) / t.length, p95: pct(t, 95), max: Math.max(...t) });

(async () => {
  await resetDb();
  const server = http.createServer(app);
  attachSocketServer(server);
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const call = async (method, url, token, body) => {
    const t0 = performance.now();
    const res = await fetch(base + url, { method, headers: { 'content-type': 'application/json', ...(token ? { authorization: `Bearer ${token}` } : {}) },
      body: body ? JSON.stringify(body) : undefined });
    await res.text();
    return { status: res.status, time: performance.now() - t0 };
  };

  const elderly = await registerAndLogin('elderly');
  const family = await registerAndLogin('family');
  const stranger = await registerAndLogin('family');
  const loner = await approvedCaregiver({ km: 30 });
  for (let i = 0; i < 10; i += 1) await approvedCaregiver({ km: 1 + i * 0.8 });
  await linkFamily(family.user.userId, elderly.user.userId, 'approved');
  const rows = [];

  // NFR-TC01 response time of the main functions (target: every request within 3 s)
  const ops = [
    ['Log in', () => call('POST', '/api/auth/login', null, { identifier: elderly.user.username, password: 'Secret123' })],
    ['Request a service (with AI recommendation)', () => call('POST', '/api/requests', elderly.token, {
      requestType: 'service', serviceCategory: 'home_cleaning', scheduledAt: inHours(24), durationMinutes: 60, address: '12 Rose Street',
      latitude: CENTRE.lat, longitude: CENTRE.lng })],
    ['Family dashboard (relative\'s page)', () => call('GET', `/api/family/elderly/${elderly.user.userId}/overview`, family.token)],
    ['Medicine list', () => call('GET', `/api/medications`, elderly.token)],
    ['Notification list', () => call('GET', '/api/users/me/notifications', family.token)],
  ];
  const tc01 = [];
  for (const [name, op] of ops) {
    const times = [];
    for (let i = 0; i < (name === 'Log in' ? 8 : 30); i += 1) {
      const r = await op();
      if (r.status >= 400) throw new Error(`${name}: HTTP ${r.status}`);
      times.push(r.time);
    }
    tc01.push([name, stats(times)]);
  }
  const worst01 = Math.max(...tc01.map(([, s]) => s.max));
  rows.push(['NFR-TC01', 'Response time of the main functions within 3 seconds', tc01.map(([n, s]) => `${n}: mean ${ms(s.mean)}, 95th percentile ${ms(s.p95)}, max ${ms(s.max)} (${s.n} requests)`),
    `Slowest single request: ${ms(worst01)}`, worst01 < 3000]);

  // NFR-TC02 SOS delivery time: from pressing SOS (request sent) to the family member's phone receiving the alert
  const fam = connect(base, { auth: { token: family.token }, transports: ['websocket'], forceNew: true, reconnection: false });
  await new Promise((res, rej) => { fam.on('connect', res); fam.on('connect_error', rej); });
  const lat = [];
  for (let i = 0; i < 10; i += 1) {
    const got = new Promise((res) => fam.once('notification', (p) => res(p)));
    const t0 = performance.now();
    const r = await call('POST', '/api/sos', elderly.token, { latitude: CENTRE.lat, longitude: CENTRE.lng, address: '12 Rose Street' });
    const n = await got;
    lat.push(performance.now() - t0);
    if (r.status !== 201) throw new Error(`SOS HTTP ${r.status}`);
    const act = await (await fetch(`${base}/api/sos/active`, { headers: { authorization: `Bearer ${elderly.token}` } })).json();
    const alertId = (act.alerts && act.alerts[0] ? act.alerts[0] : (act.alert || act)).alertId;
    if (!alertId) throw new Error(`no active alert: ${JSON.stringify(act).slice(0, 200)}`);
    const cancelled = new Promise((res) => fam.once('notification', res));
    await call('POST', `/api/sos/${alertId}/cancel`, elderly.token);
    await cancelled;
  }
  const s02 = stats(lat);
  rows.push(['NFR-TC02', 'SOS alert reaches a connected family member within 5 seconds', [`${s02.n} alerts: mean ${ms(s02.mean)}, 95th percentile ${ms(s02.p95)}, max ${ms(s02.max)}`],
    `Slowest alert: ${ms(s02.max)}`, s02.max < 5000]);
  fam.close();

  // NFR-TC03 concurrent users: 50 users at the same time, 20 requests each (family dashboard and notifications)
  const users = 50; const each = 20; const times03 = []; let errors = 0;
  const t0 = performance.now();
  await Promise.all(Array.from({ length: users }, async (_, u) => {
    for (let i = 0; i < each; i += 1) {
      const r = (u + i) % 2 ? await call('GET', `/api/family/elderly/${elderly.user.userId}/overview`, family.token)
        : await call('GET', '/api/users/me/notifications', family.token);
      if (r.status >= 400) errors += 1;
      times03.push(r.time);
    }
  }));
  const total = (performance.now() - t0) / 1000;
  const s03 = stats(times03);
  rows.push(['NFR-TC03', 'Many requests at the same time without slowing down', [`${users} simultaneous users x ${each} requests = ${s03.n} requests in ${total.toFixed(1)} s (${(s03.n / total).toFixed(0)} requests per second)`,
    `Response time: mean ${ms(s03.mean)}, 95th percentile ${ms(s03.p95)}, max ${ms(s03.max)}; failed requests: ${errors}`],
    `95th percentile ${ms(s03.p95)}, ${errors} errors`, s03.p95 < 3000 && errors === 0]);

  // NFR-TC07 authorization: protected health information is not given to people without access
  const checks = [
    ['Family member without an approved link opens the relative\'s page', await call('GET', `/api/family/elderly/${elderly.user.userId}/overview`, stranger.token), 404],
    ['Caregiver without a request opens the elderly user\'s medicines', await call('GET', `/api/medications?elderlyId=${elderly.user.userId}`, loner.token), 403],
    ['Caregiver without a request opens the elderly user\'s health readings', await call('GET', `/api/vitals/readings?elderlyId=${elderly.user.userId}`, loner.token), 403],
    ['Elderly user calls an administrator function', await call('GET', '/api/admin/users', elderly.token), 403],
    ['Request without a login token', await call('GET', '/api/users/me', null), 401],
  ];
  rows.push(['NFR-TC07', 'Unapproved users cannot see another user\'s protected health information',
    checks.map(([n, r, exp]) => `${n}: HTTP ${r.status} (expected ${exp})`), `${checks.filter(([, r, e]) => r.status === e).length} of ${checks.length} refused as expected`,
    checks.every(([, r, e]) => r.status === e)]);

  hub.detach();
  await new Promise((r) => server.close(r));
  await pool.end();

  const env = `${os.cpus()[0].model.trim()}, ${Math.round(os.totalmem() / 2 ** 30)} GB RAM, ${os.type()} ${os.release()}, Node.js ${process.version}, MySQL 8.4 in Docker, back end and database on the same laptop`;
  const md = ['# Non-functional requirement tests: results', '',
    `Produced by \`backend/tests/nfr/nfr.js\` on ${new Date().toISOString().replace('T', ' ').slice(0, 16)} UTC. Every value was measured by running the real back end`,
    `(Express, Socket.IO, MySQL with the separate \`eldera_test\` database). Test environment: ${env}.`, '',
    `**Result: ${rows.filter((r) => r[4]).length} of ${rows.length} measured requirements met.**`, '',
    '| ID | Requirement | Measurement | Result | Pass / Fail |', '|---|---|---|---|---|',
    ...rows.map(([id, req, meas, res, pass]) => `| ${id} | ${req} | ${meas.join('<br>')} | ${res} | ${pass ? 'Pass' : 'Fail'} |`), ''];
  const out = path.join(__dirname, '..', '..', '..', 'docs', 'testing', 'NFR_RESULTS.md');
  fs.writeFileSync(out, md.join('\n'));
  console.log(md.join('\n'));
})().catch((e) => { console.error(e); process.exit(1); });
