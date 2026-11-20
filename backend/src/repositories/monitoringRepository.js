// Read-only queries for monitoring: the family dashboard (UC008) and the admin request panel (UC020).
const pool = require('../db/pool');

/** Requests of one elderly user that changed in the last `days` days, newest change first. */
async function recentRequests(elderlyId, days) {
  const [rows] = await pool.query(
    `SELECT r.request_id, r.request_type, r.service_category, r.activity, r.status, r.scheduled_at, r.duration_minutes,
            c.name AS caregiver_name, r.updated_at AS changed_at
       FROM service_request r LEFT JOIN users c ON c.user_id = r.caregiver_id
      WHERE r.elderly_id = ? AND r.updated_at >= DATE_SUB(UTC_TIMESTAMP(), INTERVAL ? DAY)
      ORDER BY r.updated_at DESC`, [elderlyId, days],
  );
  return rows;
}

async function recentAlerts(elderlyId, days) {
  const [rows] = await pool.query(
    `SELECT a.alert_id, a.status, a.alert_time, a.address, a.resolved_at, a.cancelled_at, h.name AS resolver_name,
            COALESCE(a.resolved_at, a.cancelled_at, a.alert_time) AS changed_at
       FROM sos_alert a LEFT JOIN users h ON h.user_id = a.resolved_by
      WHERE a.elderly_id = ? AND a.alert_time >= DATE_SUB(UTC_TIMESTAMP(), INTERVAL ? DAY)
      ORDER BY a.alert_time DESC`, [elderlyId, days],
  );
  return rows;
}

async function recentDoses(elderlyId, days) {
  const [rows] = await pool.query(
    `SELECT l.log_id, l.medication_id, l.status, l.scheduled_for, l.acknowledged_at, m.name, m.dosage,
            TIME_FORMAT(s.time_of_day, '%H:%i') AS time, COALESCE(l.acknowledged_at, l.recorded_at) AS changed_at
       FROM medication_log l
       JOIN medication m ON m.medication_id = l.medication_id
       JOIN medication_schedule s ON s.schedule_id = l.schedule_id
      WHERE l.elderly_id = ? AND l.scheduled_for >= DATE_SUB(UTC_TIMESTAMP(), INTERVAL ? DAY)
      ORDER BY l.scheduled_for DESC`, [elderlyId, days],
  );
  return rows;
}

/** Number of daily medicine times of active medicines (today's doses). */
async function dailyDoseCount(elderlyId) {
  const [[row]] = await pool.query(
    `SELECT COUNT(*) AS n FROM medication_schedule s JOIN medication m ON m.medication_id = s.medication_id
      WHERE m.elderly_id = ? AND m.is_active = 1`, [elderlyId],
  );
  return row.n;
}

/** The next request that is not finished: in progress first, then the soonest scheduled. */
async function nextRequest(elderlyId) {
  const [rows] = await pool.query(
    `SELECT r.request_id, r.request_type, r.service_category, r.activity, r.status, r.scheduled_at, c.name AS caregiver_name
       FROM service_request r LEFT JOIN users c ON c.user_id = r.caregiver_id
      WHERE r.elderly_id = ? AND r.status IN ('pending', 'recommended', 'assigned', 'in_progress')
        AND (r.status = 'in_progress' OR DATE_ADD(r.scheduled_at, INTERVAL r.duration_minutes MINUTE) >= UTC_TIMESTAMP())
      ORDER BY r.status = 'in_progress' DESC, r.scheduled_at ASC LIMIT 1`, [elderlyId],
  );
  return rows[0] || null;
}

// ------------------------------------------------------------------ UC020 admin

const STATUSES = ['pending', 'recommended', 'assigned', 'in_progress', 'completed', 'cancelled'];

/** All requests with filters; `search` matches the elderly user's or caregiver's name or the request number. */
async function listRequests({ status, requestType, search, page, pageSize }) {
  const where = [];
  const args = [];
  if (status) { where.push('r.status = ?'); args.push(status); }
  if (requestType) { where.push('r.request_type = ?'); args.push(requestType); }
  if (search) {
    where.push('(e.name LIKE ? OR c.name LIKE ? OR r.request_id = ?)');
    args.push(`%${search}%`, `%${search}%`, Number(search) || 0);
  }
  const filter = where.length ? `WHERE ${where.join(' AND ')}` : '';
  const from = 'FROM service_request r JOIN users e ON e.user_id = r.elderly_id LEFT JOIN users c ON c.user_id = r.caregiver_id';
  const [[{ total }]] = await pool.query(`SELECT COUNT(*) AS total ${from} ${filter}`, args);
  const [rows] = await pool.query(
    `SELECT r.*, e.name AS elderly_name, c.name AS caregiver_name ${from} ${filter}
      ORDER BY r.created_at DESC, r.request_id DESC LIMIT ? OFFSET ?`,
    [...args, pageSize, (page - 1) * pageSize],
  );
  return { rows, total };
}

/** How many requests are in each status (the filter chips show these numbers). */
async function countByStatus() {
  const [rows] = await pool.query('SELECT status, COUNT(*) AS n FROM service_request GROUP BY status');
  const counts = Object.fromEntries(STATUSES.map((s) => [s, 0]));
  rows.forEach((r) => { counts[r.status] = r.n; });
  return counts;
}

module.exports = { recentRequests, recentAlerts, recentDoses, dailyDoseCount, nextRequest, listRequests, countByStatus, STATUSES };
