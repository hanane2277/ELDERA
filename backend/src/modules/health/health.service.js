// CR-41 Blood pressure and blood sugar readings.
// The elderly user, an approved family member or the caregiver who is working for them now enters a reading.
// Every reading is classed low / normal / high; an out-of-range reading tells the family and feeds the wellbeing score.
//
// Ranges (simple home-monitoring limits, not a diagnosis):
//   blood pressure  low  < 90 / 60      high >= 140 / 90 mmHg
//   blood sugar     low  < 70 mg/dL     high > 130 fasting, > 180 after a meal, > 200 at a random time
const pool = require('../../db/pool');
const familyRepository = require('../../repositories/familyRepository');
const notifier = require('../../notifications/notifier');
const { assertAccess } = require('../medications/medications.service');
const wellbeing = require('../wellbeing/wellbeing.service');

const SUGAR_HIGH = { fasting: 130, after_meal: 180, random: 200 };
const SUGAR_LOW = 70;
const CONTEXT_LABEL = { fasting: 'before eating', after_meal: 'after a meal', random: 'at a random time' };

/** low / normal / high for one reading. */
function classify(r) {
  if (r.type === 'blood_pressure') {
    if (r.systolic >= 140 || r.diastolic >= 90) return 'high';
    if (r.systolic < 90 || r.diastolic < 60) return 'low';
    return 'normal';
  }
  if (r.sugar < SUGAR_LOW) return 'low';
  if (r.sugar > SUGAR_HIGH[r.sugarContext || 'random']) return 'high';
  return 'normal';
}

const valueText = (r) => (r.type === 'blood_pressure' ? `${r.systolic}/${r.diastolic} mmHg` : `${r.sugar} mg/dL`);
const kindText = (type) => (type === 'blood_pressure' ? 'blood pressure' : 'blood sugar');

const toPublic = (row) => ({
  readingId: row.reading_id,
  elderlyId: row.elderly_id,
  type: row.type,
  systolic: row.systolic,
  diastolic: row.diastolic,
  sugar: row.sugar,
  sugarContext: row.sugar_context,
  status: row.status,
  note: row.note,
  measuredAt: row.measured_at,
  recordedBy: row.recorder_name ?? null,
});

async function add(user, elderlyId, input) {
  const elderly = await assertAccess(user, elderlyId);
  const reading = { ...input, sugarContext: input.type === 'blood_sugar' ? (input.sugarContext || 'random') : null };
  const status = classify(reading);
  const measuredAt = input.measuredAt || new Date();
  const [r] = await pool.query(
    `INSERT INTO health_reading (elderly_id, type, systolic, diastolic, sugar, sugar_context, status, is_abnormal, note, measured_at, recorded_by)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    [elderlyId, reading.type, reading.systolic ?? null, reading.diastolic ?? null, reading.sugar ?? null, reading.sugarContext,
      status, status === 'normal' ? 0 : 1, input.note ?? null, measuredAt, user.user_id],
  );
  if (status !== 'normal') {
    // Family hears about every out-of-range reading (not the person who entered it).
    const familyIds = (await familyRepository.approvedFamilyIds(elderlyId)).filter((id) => id !== user.user_id);
    const context = reading.type === 'blood_sugar' ? ` (${CONTEXT_LABEL[reading.sugarContext]})` : '';
    await notifier.sendMany(familyIds, {
      type: 'health_alert',
      title: `${elderly.name}'s ${kindText(reading.type)} is ${status}`,
      message: `${elderly.name}'s ${kindText(reading.type)} was ${valueText(reading)}${context}, which is ${status === 'high' ? 'higher' : 'lower'} than normal.`,
      relatedId: elderlyId,
    });
    await wellbeing.checkOne(elderlyId);
  }
  return toPublic((await list(user, elderlyId, 1, r.insertId))[0]);
}

/** Readings of the last [days] days, newest first (or one reading by id). */
async function list(user, elderlyId, days = 30, onlyId = null) {
  if (!onlyId) await assertAccess(user, elderlyId);
  const [rows] = await pool.query(
    `SELECT h.*, u.name AS recorder_name FROM health_reading h JOIN users u ON u.user_id = h.recorded_by
     WHERE h.elderly_id = ? AND ${onlyId ? 'h.reading_id = ?' : 'h.measured_at >= DATE_SUB(UTC_TIMESTAMP(), INTERVAL ? DAY)'}
     ORDER BY h.measured_at DESC, h.reading_id DESC`,
    [elderlyId, onlyId || days],
  );
  return onlyId ? rows : rows.map(toPublic);
}

/** The latest reading of each kind by the time it was measured, not entered (dashboard line and family page). */
async function latest(elderlyId) {
  const [rows] = await pool.query(
    `SELECT h.*, NULL AS recorder_name FROM health_reading h
     WHERE h.elderly_id = ? AND NOT EXISTS (
       SELECT 1 FROM health_reading x WHERE x.elderly_id = h.elderly_id AND x.type = h.type
         AND (x.measured_at > h.measured_at OR (x.measured_at = h.measured_at AND x.reading_id > h.reading_id)))`,
    [elderlyId],
  );
  const byType = Object.fromEntries(rows.map((r) => [r.type, toPublic(r)]));
  return { bloodPressure: byType.blood_pressure ?? null, bloodSugar: byType.blood_sugar ?? null };
}

async function remove(user, readingId) {
  const [[row]] = await pool.query('SELECT elderly_id, recorded_by FROM health_reading WHERE reading_id = ?', [readingId]);
  if (!row) throw require('../../utils/httpError').errors.notFound('Reading not found');
  await assertAccess(user, row.elderly_id);
  await pool.query('DELETE FROM health_reading WHERE reading_id = ?', [readingId]);
}

module.exports = { add, list, latest, remove, classify, SUGAR_HIGH, SUGAR_LOW };
