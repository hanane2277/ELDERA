// Which profile fields each role is allowed to have / change (RBAC on data).
const COMMON = ['name', 'phoneNumber', 'address', 'latitude', 'longitude', 'profilePhoto'];

const ROLE_FIELDS = {
  elderly: [...COMMON, 'medicalNotes', 'emergencyContactName', 'emergencyContactPhone'],
  caregiver: [...COMMON, 'experienceYears', 'specialization'],
  family: [...COMMON],
  admin: [...COMMON],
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

module.exports = { ROLE_FIELDS, pickForRole };
