// Which profile fields each role is allowed to have / change (RBAC on data).
const COMMON = ['name', 'phoneNumber', 'address', 'latitude', 'longitude', 'profilePhoto'];

const ROLE_FIELDS = {
  elderly: [...COMMON, 'medicalNotes', 'emergencyContactName', 'emergencyContactPhone'],
  caregiver: [...COMMON, 'experienceYears', 'specialization'],
  family: [...COMMON],
  admin: [...COMMON],
};

// Fields that must be filled in at registration and can never be cleared later (CR-27).
// Only the emergency contact *name* stays optional for elderly users.
const FIELD_LABELS = {
  address: 'Home address',
  medicalNotes: 'Medical notes',
  emergencyContactPhone: 'Emergency contact phone',
  experienceYears: 'Years of experience',
  specialization: 'Specialization',
};
const REQUIRED_FIELDS = {
  elderly: ['address', 'medicalNotes', 'emergencyContactPhone'],
  caregiver: ['address', 'experienceYears', 'specialization'],
  family: ['address'],
  admin: [],
};

// Keeps only the keys allowed for `role`; returns { allowed, rejected }.
function pickForRole(role, data) {
  const allowedKeys = ROLE_FIELDS[role] || COMMON;
  const allowed = {};
  const rejected = [];
  for (const [key, value] of Object.entries(data)) {
    if (value === undefined) continue;
    if (allowedKeys.includes(key)) allowed[key] = value;
    else rejected.push(key);
  }
  return { allowed, rejected };
}

const isEmpty = (v) => v === undefined || v === null || (typeof v === 'string' && v.trim() === '');

/**
 * Returns [{ field, message }] for required fields of `role` that are missing.
 * partial = true (profile updates): only fields that are present but emptied are reported.
 */
function missingRequired(role, data, { partial = false } = {}) {
  return (REQUIRED_FIELDS[role] || [])
    .filter((field) => (partial ? field in data && data[field] !== undefined && isEmpty(data[field]) : isEmpty(data[field])))
    .map((field) => ({ field, message: `${FIELD_LABELS[field]} is required` }));
}

module.exports = { ROLE_FIELDS, REQUIRED_FIELDS, pickForRole, missingRequired };
