// Data access for `chat_message` and the chat contact rules (UC011, CR-09).
const pool = require('../db/pool');

// A caregiver "works with" an elderly user once they accepted one of their requests (caregiver_id is set on accept).
const CAREGIVER_OF = "SELECT DISTINCT elderly_id, caregiver_id FROM service_request WHERE caregiver_id IS NOT NULL";

/**
 * Everybody this user may chat with (CR-09), with the reason shown under the name:
 * elderly <-> approved family; elderly <-> caregivers who have (or had) an accepted request with them;
 * family <-> those same caregivers. Admins have no chat.
 */
async function contactsOf(user) {
  const id = user.user_id;
  let rows = [];
  if (user.user_type === 'elderly') {
    [rows] = await pool.query(
      `SELECT u.user_id, u.name, u.user_type, CONCAT('Family (', l.relationship, ')') AS relation
         FROM family_link l JOIN users u ON u.user_id = l.family_id
        WHERE l.elderly_id = ? AND l.status = 'approved' AND u.is_active = 1
       UNION
       SELECT u.user_id, u.name, u.user_type, 'Your caregiver'
         FROM (${CAREGIVER_OF}) c JOIN users u ON u.user_id = c.caregiver_id
        WHERE c.elderly_id = ? AND u.is_active = 1`, [id, id],
    );
  } else if (user.user_type === 'caregiver') {
    [rows] = await pool.query(
      `SELECT u.user_id, u.name, u.user_type, 'You care for them'
         FROM (${CAREGIVER_OF}) c JOIN users u ON u.user_id = c.elderly_id
        WHERE c.caregiver_id = ? AND u.is_active = 1
       UNION
       SELECT u.user_id, u.name, u.user_type, CONCAT('Family of ', e.name)
         FROM (${CAREGIVER_OF}) c
         JOIN family_link l ON l.elderly_id = c.elderly_id AND l.status = 'approved'
         JOIN users u ON u.user_id = l.family_id
         JOIN users e ON e.user_id = c.elderly_id
        WHERE c.caregiver_id = ? AND u.is_active = 1`, [id, id],
    );
  } else if (user.user_type === 'family') {
    [rows] = await pool.query(
      `SELECT u.user_id, u.name, u.user_type, CONCAT('Your ', l.relationship) AS relation
         FROM family_link l JOIN users u ON u.user_id = l.elderly_id
        WHERE l.family_id = ? AND l.status = 'approved' AND u.is_active = 1
       UNION
       SELECT u.user_id, u.name, u.user_type, CONCAT('Caregiver of ', e.name)
         FROM family_link l
         JOIN (${CAREGIVER_OF}) c ON c.elderly_id = l.elderly_id
         JOIN users u ON u.user_id = c.caregiver_id
         JOIN users e ON e.user_id = l.elderly_id
        WHERE l.family_id = ? AND l.status = 'approved' AND u.is_active = 1`, [id, id],
    );
  }
  // The same person can appear twice (e.g. caregiver of two family members): keep the first reason.
  const seen = new Map();
  for (const r of rows) {
    if (!seen.has(r.user_id)) seen.set(r.user_id, { userId: r.user_id, name: r.name, role: r.user_type, relation: Object.values(r)[3] });
  }
  return [...seen.values()];
}

/** Last message and unread count per contact, for the contact list. */
async function summaries(userId) {
  const [rows] = await pool.query(
    `SELECT IF(m.sender_id = ?, m.receiver_id, m.sender_id) AS other_id, m.content, m.sent_at, m.sender_id
       FROM chat_message m
       JOIN (SELECT MAX(message_id) AS id FROM chat_message WHERE sender_id = ? OR receiver_id = ?
              GROUP BY IF(sender_id = ?, receiver_id, sender_id)) last ON last.id = m.message_id`,
    [userId, userId, userId, userId],
  );
  const [unread] = await pool.query(
    'SELECT sender_id, COUNT(*) AS n FROM chat_message WHERE receiver_id = ? AND is_read = 0 GROUP BY sender_id', [userId],
  );
  return { last: new Map(rows.map((r) => [r.other_id, r])), unread: new Map(unread.map((u) => [u.sender_id, u.n])) };
}

async function create(senderId, receiverId, content) {
  const [r] = await pool.query('INSERT INTO chat_message (sender_id, receiver_id, content) VALUES (?, ?, ?)', [senderId, receiverId, content]);
  const [[row]] = await pool.query('SELECT * FROM chat_message WHERE message_id = ?', [r.insertId]);
  return row;
}

/** Messages between two users, oldest first; `beforeId` loads older pages. */
async function conversation(a, b, { beforeId = null, limit = 50 } = {}) {
  const [rows] = await pool.query(
    `SELECT * FROM chat_message
      WHERE ((sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?))
        AND (? IS NULL OR message_id < ?)
      ORDER BY message_id DESC LIMIT ?`,
    [a, b, b, a, beforeId, beforeId, limit],
  );
  return rows.reverse();
}

async function markRead(receiverId, senderId) {
  const [r] = await pool.query('UPDATE chat_message SET is_read = 1 WHERE receiver_id = ? AND sender_id = ? AND is_read = 0', [receiverId, senderId]);
  return r.affectedRows;
}

module.exports = { contactsOf, summaries, create, conversation, markRead };
