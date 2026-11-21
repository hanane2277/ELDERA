// CR-39 Wellbeing insight and "no news" alerts.
// Collects the signals for one elderly user, scores them (wellbeing.model.js) and tells the approved family members
// when the pattern is worrying. A background job runs every few minutes (server.js); a new mood answer runs it at once.
const pool = require('../../db/pool');
const env = require('../../config/env');
const familyRepository = require('../../repositories/familyRepository');
const notifier = require('../../notifications/notifier');
const { assessSignals, WINDOW_DAYS, SOS_DAYS } = require('./wellbeing.model');

const HOUR = 3600 * 1000;
const RANK = { low: 0, medium: 1, high: 2 };

/** The elderly user's local day, e.g. 2026-11-22 (the server runs in the same time zone as the users). */
function localDate(d) {
  const p = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}
const startOfDay = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate());
const firstName = (name) => name.split(' ')[0];

/** Blood pressure / sugar readings of the last days (CR-41). Returns zero readings until that table exists. */
async function vitalsSignals(elderlyId, since) {
  try {
    const [[r]] = await pool.query(
      'SELECT COUNT(*) AS readings, COALESCE(SUM(is_abnormal), 0) AS abnormal FROM health_reading WHERE elderly_id = ? AND measured_at >= ?',
      [elderlyId, since],
    );
    return { readings: Number(r.readings), abnormalReadings: Number(r.abnormal) };
  } catch (e) {
    if (e.code === 'ER_NO_SUCH_TABLE') return { readings: 0, abnormalReadings: 0 };
    throw e;
  }
}

async function collectSignals(elderly, now) {
  const id = elderly.user_id;
  const fromDay = localDate(new Date(now.getTime() - (WINDOW_DAYS - 1) * 24 * HOUR));
  const windowStart = new Date(now.getTime() - WINDOW_DAYS * 24 * HOUR);
  const [moods] = await pool.query(
    'SELECT mood, COUNT(*) AS n FROM mood_checkin WHERE elderly_id = ? AND checkin_date BETWEEN ? AND ? GROUP BY mood',
    [id, fromDay, localDate(now)],
  );
  const [doses] = await pool.query(
    'SELECT status, COUNT(*) AS n FROM medication_log WHERE elderly_id = ? AND scheduled_for BETWEEN ? AND ? GROUP BY status',
    [id, windowStart, now],
  );
  const [[sos]] = await pool.query(
    "SELECT COUNT(*) AS n FROM sos_alert WHERE elderly_id = ? AND status <> 'cancelled' AND alert_time BETWEEN ? AND ?",
    [id, new Date(now.getTime() - SOS_DAYS * 24 * HOUR), now],
  );
  const count = (rows, key) => Number(rows.find((r) => r.mood === key || r.status === key)?.n || 0);
  // No record yet (account from before CR-39, or never used): unknown, so it does not count.
  const lastSeen = elderly.last_active_at;
  return {
    notWellDays: count(moods, 'not_well'),
    okayDays: count(moods, 'okay'),
    missedDoses: count(doses, 'missed'),
    dueDoses: count(doses, 'missed') + count(doses, 'taken'),
    sosCount: Number(sos.n),
    hoursInactive: lastSeen ? Math.max(0, (now - new Date(lastSeen)) / HOUR) : null,
    ...(await vitalsSignals(id, windowStart)),
  };
}

async function loadElderly(elderlyId) {
  const [[u]] = await pool.query(
    "SELECT user_id, name, last_active_at, created_at FROM users WHERE user_id = ? AND user_type = 'elderly'", [elderlyId],
  );
  return u || null;
}

/** The current wellbeing picture of one elderly user (shown on the family dashboard). */
async function assess(elderlyId, now = new Date()) {
  const elderly = await loadElderly(elderlyId);
  if (!elderly) return null;
  const signals = await collectSignals(elderly, now);
  return { ...assessSignals(signals), signals, checkedAt: now.toISOString() };
}

/** Risk alert: once a day per level; again the same day only if it gets worse (medium -> high). */
async function riskAlert(elderly, a, day, familyIds) {
  if (a.level === 'low') return false;
  const [[prev]] = await pool.query(
    "SELECT level FROM wellbeing_alert WHERE elderly_id = ? AND kind = 'risk' AND alert_date = ?", [elderly.user_id, day],
  );
  if (prev && RANK[prev.level] >= RANK[a.level]) return false;
  await pool.query(
    `INSERT INTO wellbeing_alert (elderly_id, kind, alert_date, level, score, reasons) VALUES (?, 'risk', ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE level = VALUES(level), score = VALUES(score), reasons = VALUES(reasons)`,
    [elderly.user_id, day, a.level, a.score, a.reasons.join('. ')],
  );
  await notifier.sendMany(familyIds, {
    type: 'wellbeing',
    title: a.level === 'high' ? `${elderly.name} may need help` : `Keep an eye on ${elderly.name}`,
    message: `${a.reasons.join('. ')}. You may want to call or visit ${firstName(elderly.name)}.`,
    relatedId: elderly.user_id,
  });
  return true;
}

/** "No news": after NO_NEWS_HOUR, no mood answer and no use of the app since midnight. Once a day. */
async function noNewsAlert(elderly, now, day, familyIds) {
  if (now.getHours() < env.noNewsHour) return false;
  const today = startOfDay(now);
  if (new Date(elderly.created_at) >= today) return false; // joined today
  if (!elderly.last_active_at) return false; // no record yet: we cannot tell
  if (new Date(elderly.last_active_at) >= today) return false;
  const [[mood]] = await pool.query('SELECT 1 AS yes FROM mood_checkin WHERE elderly_id = ? AND checkin_date = ?', [elderly.user_id, day]);
  if (mood) return false;
  const [r] = await pool.query(
    "INSERT IGNORE INTO wellbeing_alert (elderly_id, kind, alert_date) VALUES (?, 'no_news', ?)", [elderly.user_id, day],
  );
  if (!r.affectedRows) return false; // already told today
  await notifier.sendMany(familyIds, {
    type: 'no_news',
    title: `No news from ${elderly.name} today`,
    message: `${elderly.name} has not opened ELDERA or said how they feel today. You may want to call to check that ${firstName(elderly.name)} is all right.`,
    relatedId: elderly.user_id,
  });
  return true;
}

/** Checks one elderly user and tells their family if needed. Returns the number of alerts sent. */
async function checkOne(elderlyId, now = new Date()) {
  const elderly = await loadElderly(elderlyId);
  if (!elderly) return 0;
  const familyIds = await familyRepository.approvedFamilyIds(elderlyId);
  if (!familyIds.length) return 0;
  const day = localDate(now);
  const a = { ...assessSignals(await collectSignals(elderly, now)) };
  let sent = 0;
  if (await riskAlert(elderly, a, day, familyIds)) sent += 1;
  if (await noNewsAlert(elderly, now, day, familyIds)) sent += 1;
  return sent;
}

/** Background job: every active elderly user who has at least one approved family member. */
async function runChecks(now = new Date()) {
  const [rows] = await pool.query(
    `SELECT DISTINCT u.user_id FROM users u JOIN family_link f ON f.elderly_id = u.user_id AND f.status = 'approved'
     WHERE u.user_type = 'elderly' AND u.is_active = 1`,
  );
  let sent = 0;
  for (const r of rows) sent += await checkOne(r.user_id, now);
  return sent;
}

/** Remembers that the elderly user used the app (at most every 5 minutes, to keep writes low). */
async function touch(user) {
  if (user.user_type !== 'elderly') return;
  if (user.last_active_at && Date.now() - new Date(user.last_active_at) < 5 * 60 * 1000) return;
  await pool.query('UPDATE users SET last_active_at = UTC_TIMESTAMP(), updated_at = updated_at WHERE user_id = ?', [user.user_id]);
}

module.exports = { assess, checkOne, runChecks, touch, localDate };
