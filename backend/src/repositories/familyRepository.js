// Read access to approved family links (family_link, CR-08). Linking itself (UC018 / UC024) is built in Sprint 4.
const pool = require('../db/pool');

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

module.exports = { approvedFamilyIds, linkedElderlyIds, isApprovedFamily, relationship };
