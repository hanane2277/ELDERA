// Data access for `caregiver_rating` (UC022 Rate Caregiver).
const pool = require('../db/pool');

async function create({ requestId, elderlyId, caregiverId, stars, comment }, conn = pool) {
  await conn.query(
    'INSERT INTO caregiver_rating (request_id, elderly_id, caregiver_id, stars, comment) VALUES (?, ?, ?, ?, ?)',
    [requestId, elderlyId, caregiverId, stars, comment ?? null],
  );
}

/** Recalculates the caregiver's average (used by the recommendation) from all their ratings. */
async function refreshCaregiverAverage(caregiverId, conn = pool) {
  await conn.query(
    `UPDATE users u
        SET u.rating_avg = (SELECT ROUND(AVG(stars), 2) FROM caregiver_rating WHERE caregiver_id = ?),
            u.rating_count = (SELECT COUNT(*) FROM caregiver_rating WHERE caregiver_id = ?)
      WHERE u.user_id = ?`,
    [caregiverId, caregiverId, caregiverId],
  );
}

module.exports = { create, refreshCaregiverAverage };
