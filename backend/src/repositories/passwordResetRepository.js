// Data access for `password_reset` (Forgot Password, CR-26). Only code hashes are stored.
const pool = require('../db/pool');

// A new code replaces any older unused code of the same user.
async function createForUser(userId, codeHash, ttlMinutes) {
  await pool.query('UPDATE password_reset SET used_at = UTC_TIMESTAMP() WHERE user_id = ? AND used_at IS NULL', [userId]);
  await pool.query(
    'INSERT INTO password_reset (user_id, code_hash, expires_at) VALUES (?, ?, UTC_TIMESTAMP() + INTERVAL ? MINUTE)',
    [userId, codeHash, ttlMinutes],
  );
}

// The latest unused, unexpired code of the user (or null).
async function findActive(userId) {
  const [rows] = await pool.query(
    `SELECT * FROM password_reset
      WHERE user_id = ? AND used_at IS NULL AND expires_at > UTC_TIMESTAMP()
      ORDER BY reset_id DESC LIMIT 1`,
    [userId],
  );
  return rows[0] || null;
}

async function addFailedAttempt(resetId) {
  await pool.query('UPDATE password_reset SET attempts = attempts + 1 WHERE reset_id = ?', [resetId]);
}

async function markUsed(resetId) {
  await pool.query('UPDATE password_reset SET used_at = UTC_TIMESTAMP() WHERE reset_id = ?', [resetId]);
}

// Number of codes requested by the user in the last hour (limits e-mail spam).
async function countRecent(userId) {
  const [[{ n }]] = await pool.query(
    'SELECT COUNT(*) AS n FROM password_reset WHERE user_id = ? AND created_at > UTC_TIMESTAMP() - INTERVAL 1 HOUR',
    [userId],
  );
  return n;
}

// Test helper: makes the user's latest code expired.
async function expireAllForUser(userId) {
  await pool.query('UPDATE password_reset SET expires_at = UTC_TIMESTAMP() - INTERVAL 1 MINUTE WHERE user_id = ?', [userId]);
}

module.exports = { createForUser, findActive, addFailedAttempt, markUsed, countRecent, expireAllForUser };
