// Data access for `caregiver_recommendation`: the stored Top-5 of a request and the offer state of
// each caregiver in it (waiting -> offered -> accepted / declined / expired), CR-02 and CR-04.
const pool = require('../db/pool');

/** Replaces the stored Top-5 of a request with a freshly calculated list. */
async function replaceForRequest(requestId, elderlyId, ranked, conn = pool) {
  await conn.query('DELETE FROM caregiver_recommendation WHERE request_id = ?', [requestId]);
  for (const r of ranked) {
    await conn.query(
      `INSERT INTO caregiver_recommendation (request_id, caregiver_id, elderly_id, score, rank_position, distance_km)
       VALUES (?, ?, ?, ?, ?, ?)`,
      [requestId, r.userId, elderlyId, r.score, r.rank, r.distanceKm],
    );
  }
}

async function listForRequest(requestId, conn = pool) {
  const [rows] = await conn.query(
    `SELECT cr.*, u.name, u.rating_avg, u.rating_count, u.experience_years, u.specialization
       FROM caregiver_recommendation cr JOIN users u ON u.user_id = cr.caregiver_id
      WHERE cr.request_id = ? ORDER BY cr.rank_position`,
    [requestId],
  );
  return rows;
}

async function setOfferStatus(requestId, caregiverId, status, conn = pool) {
  const extra = status === 'offered' ? ', offered_at = UTC_TIMESTAMP(), responded_at = NULL'
    : ", responded_at = UTC_TIMESTAMP()";
  await conn.query(
    `UPDATE caregiver_recommendation SET offer_status = ?${extra} WHERE request_id = ? AND caregiver_id = ?`,
    [status, requestId, caregiverId],
  );
}

/** Ends every open offer of a request (used when it is cancelled or nobody is left). */
async function expireOpen(requestId, conn = pool) {
  await conn.query(
    `UPDATE caregiver_recommendation SET offer_status = 'expired', responded_at = UTC_TIMESTAMP()
      WHERE request_id = ? AND offer_status = 'offered'`,
    [requestId],
  );
}

/** Requests currently offered to this caregiver and waiting for an answer (UC009 "New Requests"). */
async function listOffersForCaregiver(caregiverId) {
  const [rows] = await pool.query(
    `SELECT cr.request_id, cr.distance_km, cr.score, cr.offered_at
       FROM caregiver_recommendation cr JOIN service_request r ON r.request_id = cr.request_id
      WHERE cr.caregiver_id = ? AND cr.offer_status = 'offered' AND r.status = 'recommended'
      ORDER BY cr.offered_at`,
    [caregiverId],
  );
  return rows;
}

/** Offers that have waited longer than `minutes` without an answer (CR-02 timeout). */
async function findStaleOffers(minutes) {
  const [rows] = await pool.query(
    `SELECT cr.request_id, cr.caregiver_id
       FROM caregiver_recommendation cr JOIN service_request r ON r.request_id = cr.request_id
      WHERE cr.offer_status = 'offered' AND r.status = 'recommended'
        AND cr.offered_at <= UTC_TIMESTAMP() - INTERVAL ? MINUTE`,
    [minutes],
  );
  return rows;
}

module.exports = { replaceForRequest, listForRequest, setOfferStatus, expireOpen, listOffersForCaregiver, findStaleOffers };
