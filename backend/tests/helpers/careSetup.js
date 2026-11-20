// Test helpers for Sprint 3: people who are connected to an elderly user.
// Family linking (UC018 / UC024) and accepted requests are created directly in the database here,
// so these tests only depend on the feature being tested.
const { pool, registerAndLogin } = require('./testUtils');

const CENTRE = { lat: 35.5617, lng: 45.4329 };
const KM_LAT = 1 / 111.2; // one kilometre north

/** An approved caregiver; available with a location `km` north of the centre (null = no location). */
async function approvedCaregiver({ km = 1, available = true } = {}) {
  const c = await registerAndLogin('caregiver');
  await pool.query(
    "UPDATE users SET approval_status = 'approved', is_available = ?, latitude = ?, longitude = ? WHERE user_id = ?",
    [available ? 1 : 0, km === null ? null : CENTRE.lat + km * KM_LAT, km === null ? null : CENTRE.lng, c.user.userId],
  );
  return c;
}

async function linkFamily(familyId, elderlyId, status = 'approved', relationship = 'Daughter') {
  await pool.query('INSERT INTO family_link (family_id, elderly_id, relationship, status) VALUES (?, ?, ?, ?)', [familyId, elderlyId, relationship, status]);
}

/** A request of this elderly user that the caregiver accepted (status assigned / in_progress / completed). */
async function acceptedRequest(elderlyId, caregiverId, status = 'assigned') {
  const [r] = await pool.query(
    `INSERT INTO service_request (elderly_id, caregiver_id, request_type, service_category, scheduled_at, duration_minutes, address, latitude, longitude, status)
     VALUES (?, ?, 'service', 'home_cleaning', DATE_ADD(UTC_TIMESTAMP(), INTERVAL 1 DAY), 60, '12 Rose Street', ?, ?, ?)`,
    [elderlyId, caregiverId, CENTRE.lat, CENTRE.lng, status],
  );
  return r.insertId;
}

async function notificationsOf(userId, type) {
  const [rows] = await pool.query('SELECT * FROM notification WHERE user_id = ? AND type = ? ORDER BY notification_id', [userId, type]);
  return rows;
}

module.exports = { CENTRE, approvedCaregiver, linkFamily, acceptedRequest, notificationsOf };
