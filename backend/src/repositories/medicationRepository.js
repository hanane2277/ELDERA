// Data access for medication, medication_schedule and medication_log (UC004, UC023, CR-07).
const pool = require('../db/pool');

/** Active medicines of an elderly user with their daily times ("08:00"), oldest first. */
async function listForElderly(elderlyId) {
  const [meds] = await pool.query(
    `SELECT m.*, u.name AS creator_name FROM medication m JOIN users u ON u.user_id = m.created_by
      WHERE m.elderly_id = ? AND m.is_active = 1 ORDER BY m.medication_id`, [elderlyId],
  );
  if (!meds.length) return [];
  const [times] = await pool.query(
    `SELECT schedule_id, medication_id, TIME_FORMAT(time_of_day, '%H:%i') AS time
       FROM medication_schedule WHERE medication_id IN (?) ORDER BY time_of_day`, [meds.map((m) => m.medication_id)],
  );
  return meds.map((m) => ({ ...m, times: times.filter((t) => t.medication_id === m.medication_id) }));
}

async function findById(medicationId) {
  const [rows] = await pool.query('SELECT * FROM medication WHERE medication_id = ?', [medicationId]);
  if (!rows[0]) return null;
  const [times] = await pool.query(
    "SELECT schedule_id, TIME_FORMAT(time_of_day, '%H:%i') AS time FROM medication_schedule WHERE medication_id = ? ORDER BY time_of_day",
    [medicationId],
  );
  return { ...rows[0], times };
}

async function create({ elderlyId, name, dosage, instructions, createdBy, times }) {
  const conn = await pool.getConnection();
  try {
    await conn.beginTransaction();
    const [r] = await conn.query(
      'INSERT INTO medication (elderly_id, name, dosage, instructions, created_by) VALUES (?, ?, ?, ?, ?)',
      [elderlyId, name, dosage, instructions ?? null, createdBy],
    );
    for (const t of times) await conn.query('INSERT INTO medication_schedule (medication_id, time_of_day) VALUES (?, ?)', [r.insertId, t]);
    await conn.commit();
    return r.insertId;
  } catch (e) {
    await conn.rollback();
    throw e;
  } finally {
    conn.release();
  }
}

/** Updates the medicine; times that stay keep their schedule (and history), removed times are deleted. */
async function update(medicationId, { name, dosage, instructions, times }) {
  const conn = await pool.getConnection();
  try {
    await conn.beginTransaction();
    await conn.query('UPDATE medication SET name = ?, dosage = ?, instructions = ? WHERE medication_id = ?',
      [name, dosage, instructions ?? null, medicationId]);
    const [current] = await conn.query(
      "SELECT schedule_id, TIME_FORMAT(time_of_day, '%H:%i') AS time FROM medication_schedule WHERE medication_id = ?", [medicationId],
    );
    for (const c of current.filter((c) => !times.includes(c.time))) {
      await conn.query('DELETE FROM medication_schedule WHERE schedule_id = ?', [c.schedule_id]);
    }
    for (const t of times.filter((t) => !current.some((c) => c.time === t))) {
      await conn.query('INSERT INTO medication_schedule (medication_id, time_of_day) VALUES (?, ?)', [medicationId, t]);
    }
    await conn.commit();
  } catch (e) {
    await conn.rollback();
    throw e;
  } finally {
    conn.release();
  }
}

/** "Delete" keeps the history: the medicine is only switched off. */
async function deactivate(medicationId) {
  await pool.query('UPDATE medication SET is_active = 0 WHERE medication_id = ?', [medicationId]);
}

async function findSchedule(scheduleId) {
  const [rows] = await pool.query(
    `SELECT s.schedule_id, TIME_FORMAT(s.time_of_day, '%H:%i') AS time, m.medication_id, m.elderly_id, m.name, m.dosage, m.is_active
       FROM medication_schedule s JOIN medication m ON m.medication_id = s.medication_id WHERE s.schedule_id = ?`, [scheduleId],
  );
  return rows[0] || null;
}

async function findLog(scheduleId, scheduledFor) {
  const [rows] = await pool.query('SELECT * FROM medication_log WHERE schedule_id = ? AND scheduled_for = ?', [scheduleId, scheduledFor]);
  return rows[0] || null;
}

/**
 * Saves the outcome of one dose. The phone may send the same dose twice (offline sync), so the
 * dose is unique; "taken" always wins over "missed" (the user may confirm late).
 */
async function saveLog({ scheduleId, medicationId, elderlyId, scheduledFor, status, reminderCount, snoozeCount }) {
  await pool.query(
    `INSERT INTO medication_log (schedule_id, medication_id, elderly_id, scheduled_for, status, reminder_count, snooze_count, acknowledged_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, IF(? = 'taken', CURRENT_TIMESTAMP, NULL))
     ON DUPLICATE KEY UPDATE
       acknowledged_at = IF(VALUES(status) = 'taken' AND status = 'missed', CURRENT_TIMESTAMP, acknowledged_at),
       status = IF(VALUES(status) = 'taken', 'taken', status),
       reminder_count = GREATEST(reminder_count, VALUES(reminder_count)),
       snooze_count = GREATEST(snooze_count, VALUES(snooze_count))`,
    [scheduleId, medicationId, elderlyId, scheduledFor, status, reminderCount, snoozeCount, status],
  );
  return findLog(scheduleId, scheduledFor);
}

/** Dose history of the last N days, newest first (UC004 view for family / caregiver). */
async function history(elderlyId, days) {
  const [rows] = await pool.query(
    `SELECT l.*, m.name, m.dosage, TIME_FORMAT(s.time_of_day, '%H:%i') AS time
       FROM medication_log l
       JOIN medication m ON m.medication_id = l.medication_id
       JOIN medication_schedule s ON s.schedule_id = l.schedule_id
      WHERE l.elderly_id = ? AND l.scheduled_for >= DATE_SUB(UTC_TIMESTAMP(), INTERVAL ? DAY)
      ORDER BY l.scheduled_for DESC, l.log_id DESC`, [elderlyId, days],
  );
  return rows;
}

module.exports = { listForElderly, findById, create, update, deactivate, findSchedule, findLog, saveLog, history };
