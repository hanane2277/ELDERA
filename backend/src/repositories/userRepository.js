// Data access for the `users` table. All SQL is parameterised (no string
// concatenation of user input) to prevent SQL injection.
const pool = require('../db/pool');

// Maps API (camelCase) field names to DB columns for updatable profile fields.
const COLUMN_MAP = {
  name: 'name',
  username: 'username',
  email: 'email',
  phoneNumber: 'phone_number',
  address: 'address',
  latitude: 'latitude',
  longitude: 'longitude',
  profilePhoto: 'profile_photo',
  medicalNotes: 'medical_notes',
  emergencyContactName: 'emergency_contact_name',
  emergencyContactPhone: 'emergency_contact_phone',
  experienceYears: 'experience_years',
  specialization: 'specialization',
};

async function findById(userId) {
  const [rows] = await pool.query('SELECT * FROM users WHERE user_id = ?', [userId]);
  return rows[0] || null;
}

async function findByEmail(email) {
  const [rows] = await pool.query('SELECT * FROM users WHERE email = ?', [email]);
  return rows[0] || null;
}

async function findByUsername(username) {
  const [rows] = await pool.query('SELECT * FROM users WHERE username = ?', [username]);
  return rows[0] || null;
}

async function findByPhone(phoneNumber) {
  const [rows] = await pool.query('SELECT * FROM users WHERE phone_number = ?', [phoneNumber]);
  return rows[0] || null;
}

/**
 * Finds the account for a login identifier (CR-25): an email (contains "@"), a phone number
 * (digits, optional "+", spaces/dashes ignored) or a username (always starts with a letter).
 */
async function findByIdentifier(identifier) {
  const value = String(identifier).trim();
  if (value.includes('@')) return findByEmail(value.toLowerCase());
  const digits = value.replace(/[\s\-()]/g, '');
  if (/^\+?[0-9]{7,15}$/.test(digits)) return findByPhone(digits);
  return findByUsername(value.toLowerCase());
}

async function create(data) {
  const isCaregiver = data.userType === 'caregiver';
  const [result] = await pool.query(
    `INSERT INTO users
       (name, username, email, password_hash, phone_number, user_type, address, latitude, longitude,
        medical_notes, emergency_contact_name, emergency_contact_phone,
        experience_years, specialization, is_available, approval_status)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    [
      data.name, data.username, data.email, data.passwordHash, data.phoneNumber, data.userType,
      data.address ?? null, data.latitude ?? null, data.longitude ?? null,
      data.medicalNotes ?? null, data.emergencyContactName ?? null, data.emergencyContactPhone ?? null,
      isCaregiver ? (data.experienceYears ?? 0) : null,
      isCaregiver ? (data.specialization ?? null) : null,
      isCaregiver ? 0 : null,              // new caregivers start unavailable
      isCaregiver ? 'pending' : null,      // and need admin approval (UC019)
    ],
  );
  return findById(result.insertId);
}

// `fields` uses API names (see COLUMN_MAP); unknown keys are ignored.
async function update(userId, fields) {
  const sets = [];
  const values = [];
  for (const [key, value] of Object.entries(fields)) {
    const column = COLUMN_MAP[key];
    if (column && value !== undefined) {
      sets.push(`${column} = ?`);
      values.push(value);
    }
  }
  if (sets.length > 0) {
    values.push(userId);
    await pool.query(`UPDATE users SET ${sets.join(', ')} WHERE user_id = ?`, values);
  }
  return findById(userId);
}

async function updatePasswordHash(userId, passwordHash) {
  await pool.query('UPDATE users SET password_hash = ? WHERE user_id = ?', [passwordHash, userId]);
}

async function setActive(userId, isActive) {
  await pool.query('UPDATE users SET is_active = ? WHERE user_id = ?', [isActive ? 1 : 0, userId]);
  return findById(userId);
}

async function setApprovalStatus(userId, status) {
  await pool.query(
    "UPDATE users SET approval_status = ? WHERE user_id = ? AND user_type = 'caregiver'",
    [status, userId],
  );
  return findById(userId);
}

// Admin list with optional filters and pagination (UC010).
async function list({ userType, approvalStatus, isActive, search, page, pageSize }) {
  const where = [];
  const values = [];
  if (userType) { where.push('user_type = ?'); values.push(userType); }
  if (approvalStatus) { where.push('approval_status = ?'); values.push(approvalStatus); }
  if (isActive !== undefined) { where.push('is_active = ?'); values.push(isActive ? 1 : 0); }
  if (search) {
    where.push('(name LIKE ? OR email LIKE ? OR username LIKE ? OR phone_number LIKE ?)');
    values.push(`%${search}%`, `%${search}%`, `%${search}%`, `%${search}%`);
  }
  const whereSql = where.length ? `WHERE ${where.join(' AND ')}` : '';

  const [[{ total }]] = await pool.query(`SELECT COUNT(*) AS total FROM users ${whereSql}`, values);
  const [rows] = await pool.query(
    `SELECT * FROM users ${whereSql} ORDER BY created_at DESC, user_id DESC LIMIT ? OFFSET ?`,
    [...values, pageSize, (page - 1) * pageSize],
  );
  return { total, rows };
}

module.exports = {
  findById, findByEmail, findByUsername, findByPhone, findByIdentifier, create, update, updatePasswordHash, setActive, setApprovalStatus, list,
};
