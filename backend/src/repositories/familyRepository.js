// Data access for `family_link` (CR-08): link requests (UC018), the elderly user's answer (UC024) and the
// approved links used by SOS, medicines, chat and the family dashboard.
const pool = require('../db/pool');

const SELECT = `
  SELECT l.*, f.name AS family_name, f.phone_number AS family_phone, e.name AS elderly_name, e.phone_number AS elderly_phone
    FROM family_link l
    JOIN users f ON f.user_id = l.family_id
    JOIN users e ON e.user_id = l.elderly_id`;

/** Family members with an approved link to this elderly user. */
async function approvedFamilyIds(elderlyId) {
  const [rows] = await pool.query("SELECT family_id FROM family_link WHERE elderly_id = ? AND status = 'approved'", [elderlyId]);
  return rows.map((r) => r.family_id);
}

/** Elderly users this family member is approved to follow. */
async function linkedElderlyIds(familyId) {
  const [rows] = await pool.query("SELECT elderly_id FROM family_link WHERE family_id = ? AND status = 'approved'", [familyId]);
  return rows.map((r) => r.elderly_id);
}

async function isApprovedFamily(familyId, elderlyId) {
  const [rows] = await pool.query(
    "SELECT 1 FROM family_link WHERE family_id = ? AND elderly_id = ? AND status = 'approved'", [familyId, elderlyId],
  );
  return rows.length > 0;
}

async function relationship(familyId, elderlyId) {
  const [[row]] = await pool.query('SELECT relationship FROM family_link WHERE family_id = ? AND elderly_id = ?', [familyId, elderlyId]);
  return row?.relationship ?? null;
}

async function findById(linkId) {
  const [rows] = await pool.query(`${SELECT} WHERE l.link_id = ?`, [linkId]);
  return rows[0] || null;
}

async function findPair(familyId, elderlyId) {
  const [rows] = await pool.query(`${SELECT} WHERE l.family_id = ? AND l.elderly_id = ?`, [familyId, elderlyId]);
  return rows[0] || null;
}

/** New request, or a rejected one asked again: back to pending. */
async function request(familyId, elderlyId, relationshipText) {
  await pool.query(
    `INSERT INTO family_link (family_id, elderly_id, relationship, status) VALUES (?, ?, ?, 'pending')
     ON DUPLICATE KEY UPDATE relationship = VALUES(relationship), status = 'pending',
       requested_at = CURRENT_TIMESTAMP, responded_at = NULL`,
    [familyId, elderlyId, relationshipText],
  );
  return findPair(familyId, elderlyId);
}

/** UC024: only a pending request can be answered. */
async function answer(linkId, status) {
  const [r] = await pool.query(
    "UPDATE family_link SET status = ?, responded_at = CURRENT_TIMESTAMP WHERE link_id = ? AND status = 'pending'", [status, linkId],
  );
  return r.affectedRows === 1;
}

async function remove(linkId) {
  await pool.query('DELETE FROM family_link WHERE link_id = ?', [linkId]);
}

/** Family member: every elderly user they asked for (any status), approved first. */
async function listForFamily(familyId) {
  const [rows] = await pool.query(`${SELECT} WHERE l.family_id = ? ORDER BY l.status = 'approved' DESC, l.requested_at DESC`, [familyId]);
  return rows;
}

/** Elderly user: waiting requests first, then approved family (rejected ones are not shown). */
async function listForElderly(elderlyId) {
  const [rows] = await pool.query(
    `${SELECT} WHERE l.elderly_id = ? AND l.status <> 'rejected' ORDER BY l.status = 'pending' DESC, l.requested_at DESC`, [elderlyId],
  );
  return rows;
}

module.exports = {
  approvedFamilyIds, linkedElderlyIds, isApprovedFamily, relationship,
  findById, findPair, request, answer, remove, listForFamily, listForElderly,
};
