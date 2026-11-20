// Data access for `sos_alert` (UC003 Emergency SOS, CR-06).
const pool = require('../db/pool');

const SELECT = `
  SELECT a.*, e.name AS elderly_name, e.phone_number AS elderly_phone, e.address AS elderly_address,
         e.emergency_contact_name, e.emergency_contact_phone, e.medical_notes, r.name AS resolver_name
    FROM sos_alert a
    JOIN users e ON e.user_id = a.elderly_id
    LEFT JOIN users r ON r.user_id = a.resolved_by`;

async function create({ elderlyId, latitude, longitude, address }) {
  const [result] = await pool.query(
    'INSERT INTO sos_alert (elderly_id, latitude, longitude, address) VALUES (?, ?, ?, ?)',
    [elderlyId, latitude ?? null, longitude ?? null, address ?? null],
  );
  return result.insertId;
}

async function findById(alertId) {
  const [rows] = await pool.query(`${SELECT} WHERE a.alert_id = ?`, [alertId]);
  return rows[0] || null;
}

async function findActiveForElderly(elderlyId) {
  const [rows] = await pool.query(`${SELECT} WHERE a.elderly_id = ? AND a.status = 'active' ORDER BY a.alert_id DESC LIMIT 1`, [elderlyId]);
  return rows[0] || null;
}

/** Active alerts this user was told about (caregiver / family view). */
async function listActiveForRecipient(userId) {
  const [rows] = await pool.query(
    `${SELECT} WHERE a.status = 'active' AND EXISTS (
       SELECT 1 FROM notification n WHERE n.type = 'sos' AND n.related_id = a.alert_id AND n.user_id = ?)
     ORDER BY a.alert_time DESC`, [userId],
  );
  return rows;
}

/** Only an active alert can change; returns false if it was already closed (by someone else). */
async function close(alertId, status, resolvedBy = null) {
  const [result] = await pool.query(
    `UPDATE sos_alert SET status = ?,
            resolved_at = IF(? = 'resolved', CURRENT_TIMESTAMP, resolved_at), resolved_by = IF(? = 'resolved', ?, resolved_by),
            cancelled_at = IF(? = 'cancelled', CURRENT_TIMESTAMP, cancelled_at)
      WHERE alert_id = ? AND status = 'active'`,
    [status, status, status, resolvedBy, status, alertId],
  );
  return result.affectedRows === 1;
}

/** Caregivers currently working for this elderly user (assigned or in progress). */
async function currentCaregiverIds(elderlyId) {
  const [rows] = await pool.query(
    "SELECT DISTINCT caregiver_id FROM service_request WHERE elderly_id = ? AND status IN ('assigned', 'in_progress') AND caregiver_id IS NOT NULL",
    [elderlyId],
  );
  return rows.map((r) => r.caregiver_id);
}

/** Approved, active, available caregivers with a known location (distance is checked in the service). */
async function availableCaregiversWithLocation() {
  const [rows] = await pool.query(
    `SELECT user_id, latitude, longitude FROM users
      WHERE user_type = 'caregiver' AND approval_status = 'approved' AND is_active = 1 AND is_available = 1
        AND latitude IS NOT NULL AND longitude IS NOT NULL`,
  );
  return rows;
}

module.exports = {
  create, findById, findActiveForElderly, listActiveForRecipient, close, currentCaregiverIds, availableCaregiversWithLocation,
};
