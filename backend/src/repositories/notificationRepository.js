// Data access for the `notification` table (in-app notification list, UC017).
// FCM push delivery is added in Sprint 3; until then notifications are stored only.
const pool = require('../db/pool');

async function create({ userId, type, title, message, relatedId = null }) {
  const [result] = await pool.query(
    'INSERT INTO notification (user_id, type, title, message, related_id) VALUES (?, ?, ?, ?, ?)',
    [userId, type, title, message, relatedId],
  );
  return result.insertId;
}

async function listForUser(userId) {
  const [rows] = await pool.query(
    'SELECT * FROM notification WHERE user_id = ? ORDER BY sent_at DESC, notification_id DESC',
    [userId],
  );
  return rows;
}

module.exports = { create, listForUser };
