// Data access for the `notification` table (in-app notification list, UC017).
// Delivery (Socket.IO + FCM push) is done by src/notifications/notifier.js.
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

async function countUnread(userId) {
  const [[row]] = await pool.query('SELECT COUNT(*) AS n FROM notification WHERE user_id = ? AND is_read = 0', [userId]);
  return row.n;
}

async function markAllRead(userId) {
  await pool.query('UPDATE notification SET is_read = 1 WHERE user_id = ? AND is_read = 0', [userId]);
}

/** Users who were sent a notification of this type about this item (used as the SOS recipient list). */
async function recipientsOf(type, relatedId) {
  const [rows] = await pool.query(
    'SELECT DISTINCT user_id FROM notification WHERE type = ? AND related_id = ?', [type, relatedId],
  );
  return rows.map((r) => r.user_id);
}

module.exports = { create, listForUser, countUnread, markAllRead, recipientsOf };
