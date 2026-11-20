// Data access for `device_token` (FCM registration tokens, several phones per user; CR-11).
const pool = require('../db/pool');

/** Saves the token for this user; a token that moved to another account (re-login on the same phone) is reassigned. */
async function save(userId, token) {
  await pool.query(
    `INSERT INTO device_token (user_id, fcm_token) VALUES (?, ?)
     ON DUPLICATE KEY UPDATE user_id = VALUES(user_id), updated_at = CURRENT_TIMESTAMP`,
    [userId, token],
  );
}

async function remove(userId, token) {
  await pool.query('DELETE FROM device_token WHERE user_id = ? AND fcm_token = ?', [userId, token]);
}

async function removeTokens(tokens) {
  if (tokens.length) await pool.query('DELETE FROM device_token WHERE fcm_token IN (?)', [tokens]);
}

async function listForUser(userId) {
  const [rows] = await pool.query('SELECT fcm_token FROM device_token WHERE user_id = ?', [userId]);
  return rows.map((r) => r.fcm_token);
}

module.exports = { save, remove, removeTokens, listForUser };
