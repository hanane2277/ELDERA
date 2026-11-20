// Data access for `service_request` (UC005, UC006, UC012, UC013, UC021). All SQL is parameterised.
const pool = require('../db/pool');

// Each request is joined with the names of the people involved, so screens need one call.
const SELECT = `
  SELECT r.*,
         e.name AS elderly_name, e.phone_number AS elderly_phone,
         c.name AS caregiver_name, c.phone_number AS caregiver_phone,
         c.rating_avg AS caregiver_rating_avg, c.rating_count AS caregiver_rating_count,
         c.experience_years AS caregiver_experience_years, c.specialization AS caregiver_specialization,
         rt.stars AS rating_stars, rt.comment AS rating_comment
    FROM service_request r
    JOIN users e ON e.user_id = r.elderly_id
    LEFT JOIN users c ON c.user_id = r.caregiver_id
    LEFT JOIN caregiver_rating rt ON rt.request_id = r.request_id`;

async function create(data, conn = pool) {
  const [result] = await conn.query(
    `INSERT INTO service_request
       (elderly_id, request_type, service_category, activity, description, scheduled_at, duration_minutes,
        address, latitude, longitude)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    [data.elderlyId, data.requestType, data.serviceCategory ?? null, data.activity ?? null, data.description ?? null,
      data.scheduledAt, data.durationMinutes, data.address, data.latitude, data.longitude],
  );
  return result.insertId;
}

async function findById(requestId, conn = pool) {
  const [rows] = await conn.query(`${SELECT} WHERE r.request_id = ?`, [requestId]);
  return rows[0] || null;
}

async function listForElderly(elderlyId) {
  const [rows] = await pool.query(`${SELECT} WHERE r.elderly_id = ? ORDER BY r.created_at DESC, r.request_id DESC`, [elderlyId]);
  return rows;
}

/** A caregiver's accepted work (UC021 "My Schedule"): assigned and in-progress first, then history. */
async function listForCaregiver(caregiverId) {
  const [rows] = await pool.query(
    `${SELECT} WHERE r.caregiver_id = ?
     ORDER BY FIELD(r.status, 'in_progress', 'assigned', 'completed', 'cancelled'), r.scheduled_at ASC`,
    [caregiverId],
  );
  return rows;
}

/**
 * Moves a request to `to` only if it is currently in one of `from` (and, optionally, belongs to the
 * given caregiver). Returns true when a row changed, so two people pressing at once cannot both win.
 */
async function transition(requestId, from, to, { caregiverId, setCaregiver, conn = pool } = {}) {
  const sets = ['status = ?'];
  const values = [to];
  if (setCaregiver !== undefined) { sets.push('caregiver_id = ?'); values.push(setCaregiver); }
  if (to === 'in_progress') sets.push('started_at = UTC_TIMESTAMP()');
  if (to === 'completed') sets.push('completed_at = UTC_TIMESTAMP()');
  if (to === 'cancelled') sets.push('cancelled_at = UTC_TIMESTAMP()');
  let where = `request_id = ? AND status IN (${from.map(() => '?').join(', ')})`;
  values.push(requestId, ...from);
  if (caregiverId !== undefined) { where += ' AND caregiver_id = ?'; values.push(caregiverId); }
  const [result] = await conn.query(`UPDATE service_request SET ${sets.join(', ')} WHERE ${where}`, values);
  return result.affectedRows === 1;
}

/**
 * Caregivers who pass the hard filters of the recommendation (CR-04): approved, active, available,
 * with a known location, and not already booked (assigned / in progress) at an overlapping time.
 */
async function findCandidateCaregivers(startAt, endAt, conn = pool) {
  const [rows] = await conn.query(
    `SELECT u.user_id, u.name, u.latitude, u.longitude, u.rating_avg, u.rating_count,
            u.experience_years, u.specialization
       FROM users u
      WHERE u.user_type = 'caregiver' AND u.approval_status = 'approved' AND u.is_active = 1
        AND u.is_available = 1 AND u.latitude IS NOT NULL AND u.longitude IS NOT NULL
        AND NOT EXISTS (
          SELECT 1 FROM service_request b
           WHERE b.caregiver_id = u.user_id AND b.status IN ('assigned', 'in_progress')
             AND b.scheduled_at < ? AND DATE_ADD(b.scheduled_at, INTERVAL b.duration_minutes MINUTE) > ?)`,
    [endAt, startAt],
  );
  return rows;
}

/** Is this one caregiver still free and eligible for the request's time (used when forwarding)? */
async function isCaregiverStillEligible(caregiverId, startAt, endAt, conn = pool) {
  const rows = await findCandidateCaregivers(startAt, endAt, conn);
  return rows.some((r) => r.user_id === caregiverId);
}

module.exports = {
  create, findById, listForElderly, listForCaregiver, transition, findCandidateCaregivers, isCaregiverStillEligible,
};
