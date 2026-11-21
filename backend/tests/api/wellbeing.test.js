// CR-39 Wellbeing insight (explainable risk score) and "no news" alerts.
const { request, app, resetDb, registerAndLogin, auth, pool } = require('../helpers/testUtils');
const { linkFamily, notificationsOf } = require('../helpers/careSetup');
const { assessSignals, WEIGHTS } = require('../../src/modules/wellbeing/wellbeing.model');
const wellbeing = require('../../src/modules/wellbeing/wellbeing.service');

const HOUR = 3600 * 1000;
const day = (offset) => wellbeing.localDate(new Date(Date.now() + offset * 24 * HOUR));

beforeAll(resetDb);
afterAll(() => pool.end());

async function setMood(elderlyId, offsetDays, mood) {
  await pool.query('INSERT INTO mood_checkin (elderly_id, checkin_date, mood) VALUES (?, ?, ?)', [elderlyId, day(offsetDays), mood]);
}

/** Dose log entries `hoursAgo` before now, e.g. [['missed', 5], ['taken', 20]]. */
async function doses(elderlyId, entries) {
  const [m] = await pool.query("INSERT INTO medication (elderly_id, name, dosage, created_by) VALUES (?, 'Metformin', '500 mg', ?)", [elderlyId, elderlyId]);
  const [s] = await pool.query("INSERT INTO medication_schedule (medication_id, time_of_day) VALUES (?, '08:00')", [m.insertId]);
  for (const [status, hoursAgo] of entries) {
    await pool.query(
      `INSERT INTO medication_log (schedule_id, medication_id, elderly_id, scheduled_for, status, acknowledged_at)
       VALUES (?, ?, ?, ?, ?, ?)`,
      [s.insertId, m.insertId, elderlyId, new Date(Date.now() - hoursAgo * HOUR), status, status === 'taken' ? new Date() : null],
    );
  }
}

/** An elderly user with an approved family member, who used the app just now. */
async function family() {
  const elderly = await registerAndLogin('elderly');
  const relative = await registerAndLogin('family');
  await linkFamily(relative.user.userId, elderly.user.userId);
  await pool.query('UPDATE users SET last_active_at = UTC_TIMESTAMP(), created_at = DATE_SUB(UTC_TIMESTAMP(), INTERVAL 10 DAY) WHERE user_id = ?', [elderly.user.userId]);
  return { elderly, relative, id: elderly.user.userId };
}

describe('CR-39 the risk model (explainable score)', () => {
  test('weights add up to 100 and a quiet week scores 0 (low)', () => {
    expect(Object.values(WEIGHTS).reduce((a, b) => a + b, 0)).toBe(100);
    const a = assessSignals({ notWellDays: 0, okayDays: 0, missedDoses: 0, dueDoses: 6, sosCount: 0, hoursInactive: 2, readings: 0 });
    expect(a).toMatchObject({ score: 0, level: 'low', reasons: [] });
  });

  test('3 days "Not well" + 2 of 6 doses missed -> 38 (medium), reasons in order of weight', () => {
    const a = assessSignals({ notWellDays: 3, okayDays: 0, missedDoses: 2, dueDoses: 6, sosCount: 0, hoursInactive: 3, readings: 0 });
    expect(a.score).toBe(38); // 30 + 25 x 1/3
    expect(a.level).toBe('medium');
    expect(a.reasons).toEqual(['Said "Not well" on 3 of the last 3 days', 'Missed 2 of 6 medicine doses in the last 3 days']);
    expect(a.factors.find((f) => f.key === 'mood')).toEqual({ key: 'mood', weight: 30, value: 1, points: 30 });
  });

  test('BVA levels: 29 low, 30 medium, 59 medium, 60 high', () => {
    // mood points = 10 per "Not well" day, medicines = 25 x share missed
    const score = (s) => assessSignals({ dueDoses: 0, readings: 0, ...s });
    const just29 = score({ notWellDays: 2, missedDoses: 7, dueDoses: 20 }); // 20 + 8.75 = 28.75
    expect(just29).toMatchObject({ score: 29, level: 'low' });
    expect(score({ notWellDays: 3 }).level).toBe('medium'); // exactly 30
    expect(score({ notWellDays: 2, missedDoses: 1, dueDoses: 4 }).level).toBe('low'); // 20 + 6.25 = 26
    expect(score({ notWellDays: 3, missedDoses: 1, dueDoses: 1, hoursInactive: 30 }).score).toBe(63); // 30 + 25 + 7.5 (rounded)
    expect(score({ notWellDays: 3, missedDoses: 1, dueDoses: 1, hoursInactive: 30 }).level).toBe('high');
    expect(score({ notWellDays: 3, missedDoses: 1, dueDoses: 1 }).level).toBe('medium'); // 55
  });

  test('inactivity: under 24 h nothing, 24-48 h half, more full; SOS counts up to 2', () => {
    const f = (s) => assessSignals({ dueDoses: 0, readings: 0, ...s }).factors;
    expect(f({ hoursInactive: 23.9 }).find((x) => x.key === 'activity').points).toBe(0);
    expect(f({ hoursInactive: 24 }).find((x) => x.key === 'activity').points).toBe(8);
    expect(f({ hoursInactive: 72 }).find((x) => x.key === 'activity').points).toBe(15);
    expect(f({ sosCount: 5 }).find((x) => x.key === 'sos').points).toBe(15);
    expect(assessSignals({ hoursInactive: 72, sosCount: 1 }).reasons).toEqual(['Has not used the app for 3 days', 'Pressed SOS once this week']);
  });
});

describe('CR-39 wellbeing from real data, and the family alert', () => {
  test('the family overview shows the score and the reasons', async () => {
    const { relative, id } = await family();
    await setMood(id, 0, 'not_well');
    await setMood(id, -1, 'not_well');
    await doses(id, [['missed', 5], ['taken', 20], ['missed', 30], ['taken', 50], ['missed', 100]]); // the last is too old
    const res = await request(app).get(`/api/family/elderly/${id}/overview`).set(auth(relative.token));
    expect(res.status).toBe(200);
    expect(res.body.wellbeing).toMatchObject({ score: 33, level: 'medium' }); // 20 + 25 x 2/4 = 32.5
    expect(res.body.wellbeing.signals).toMatchObject({ notWellDays: 2, missedDoses: 2, dueDoses: 4, sosCount: 0 });
    expect(res.body.wellbeing.reasons[0]).toBe('Said "Not well" on 2 of the last 3 days');
  });

  test('a worrying pattern tells approved family once a day, and again only when it gets worse', async () => {
    const { elderly, relative, id } = await family();
    const waiting = await registerAndLogin('family');
    await linkFamily(waiting.user.userId, id, 'pending');
    await setMood(id, -1, 'not_well');
    await setMood(id, -2, 'not_well');
    // Today's answer goes through the API: the check runs at once.
    await request(app).post('/api/moods').set(auth(elderly.token)).send({ mood: 'not_well', date: day(0) });
    let alerts = await notificationsOf(relative.user.userId, 'wellbeing');
    expect(alerts).toHaveLength(1);
    expect(alerts[0].title).toBe(`Keep an eye on ${elderly.user.name}`);
    expect(alerts[0].message).toBe(`Said "Not well" on 3 of the last 3 days. You may want to call or visit ${elderly.user.name.split(' ')[0]}.`);
    expect(await notificationsOf(waiting.user.userId, 'wellbeing')).toHaveLength(0);

    expect(await wellbeing.checkOne(id)).toBe(0); // same level, same day: nothing new
    await doses(id, [['missed', 2], ['missed', 26]]); // now 30 + 25 = 55 -> still medium
    expect(await wellbeing.checkOne(id)).toBe(0);
    await pool.query("INSERT INTO sos_alert (elderly_id, status) VALUES (?, 'resolved')", [id]); // + 7.5 -> 63 high
    expect(await wellbeing.checkOne(id)).toBe(1);
    alerts = await notificationsOf(relative.user.userId, 'wellbeing');
    expect(alerts[1].title).toBe(`${elderly.user.name} may need help`);
    const [[row]] = await pool.query("SELECT level, score FROM wellbeing_alert WHERE elderly_id = ? AND kind = 'risk'", [id]);
    expect(row).toEqual({ level: 'high', score: 63 });
  });

  test('no record of app use yet (account from before CR-39) counts as unknown, not as inactive', async () => {
    const { id } = await family();
    await pool.query('UPDATE users SET last_active_at = NULL WHERE user_id = ?', [id]);
    const a = await wellbeing.assess(id);
    expect(a.signals.hoursInactive).toBeNull();
    expect(a.factors.find((f) => f.key === 'activity').points).toBe(0);
    const noon = new Date(); noon.setHours(13, 0, 0, 0);
    expect(await wellbeing.checkOne(id, noon)).toBe(0); // and no "no news" alert either
  });

  test('a cancelled SOS (false alarm) does not count', async () => {
    const { id } = await family();
    await pool.query("INSERT INTO sos_alert (elderly_id, status) VALUES (?, 'cancelled')", [id]);
    expect((await wellbeing.assess(id)).signals.sosCount).toBe(0);
  });

  test('using the app records the last activity of elderly users only', async () => {
    const { elderly, relative, id } = await family();
    await pool.query('UPDATE users SET last_active_at = NULL WHERE user_id IN (?, ?)', [id, relative.user.userId]);
    await request(app).get('/api/users/me').set(auth(elderly.token));
    await request(app).get('/api/users/me').set(auth(relative.token));
    const [[e]] = await pool.query('SELECT last_active_at FROM users WHERE user_id = ?', [id]);
    const [[f]] = await pool.query('SELECT last_active_at FROM users WHERE user_id = ?', [relative.user.userId]);
    expect(e.last_active_at).not.toBeNull();
    expect(f.last_active_at).toBeNull();
  });
});

describe('CR-39 "no news" alert', () => {
  const at = (hour) => { const d = new Date(); d.setHours(hour, 0, 0, 0); return d; };

  async function quiet() {
    const f = await family();
    await pool.query('UPDATE users SET last_active_at = DATE_SUB(UTC_TIMESTAMP(), INTERVAL 1 DAY) WHERE user_id = ?', [f.id]);
    // last activity must be before today's local midnight
    await pool.query('UPDATE users SET last_active_at = ? WHERE user_id = ?', [new Date(at(0).getTime() - HOUR), f.id]);
    return f;
  }

  test('BVA: before 12:00 nothing; at 12:00 the family is told once', async () => {
    const { elderly, relative, id } = await quiet();
    expect(await wellbeing.checkOne(id, at(11))).toBe(0);
    expect(await wellbeing.checkOne(id, at(12))).toBe(1);
    expect(await wellbeing.checkOne(id, at(15))).toBe(0);
    const [n] = await notificationsOf(relative.user.userId, 'no_news');
    expect(n.title).toBe(`No news from ${elderly.user.name} today`);
  });

  test('no alert when the elderly user answered the mood question or used the app today', async () => {
    const a = await quiet();
    await setMood(a.id, 0, 'good');
    expect(await wellbeing.checkOne(a.id, at(13))).toBe(0);
    const b = await quiet();
    await pool.query('UPDATE users SET last_active_at = ? WHERE user_id = ?', [at(8), b.id]);
    expect(await wellbeing.checkOne(b.id, at(13))).toBe(0);
    expect(await notificationsOf(a.relative.user.userId, 'no_news')).toHaveLength(0);
  });

  test('the background job checks every elderly user with family; without family nobody is told', async () => {
    const lonely = await registerAndLogin('elderly');
    await pool.query('UPDATE users SET last_active_at = NULL, created_at = DATE_SUB(UTC_TIMESTAMP(), INTERVAL 10 DAY) WHERE user_id = ?', [lonely.user.userId]);
    const { relative } = await quiet();
    await wellbeing.runChecks(at(14));
    expect(await notificationsOf(relative.user.userId, 'no_news')).toHaveLength(1);
    const [rows] = await pool.query("SELECT * FROM wellbeing_alert WHERE elderly_id = ? AND kind = 'no_news'", [lonely.user.userId]);
    expect(rows).toHaveLength(0);
  });
});
