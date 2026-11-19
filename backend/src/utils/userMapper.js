// Converts a `users` table row into the JSON object sent to the app.
// Never exposes password_hash; only includes fields relevant to the user's role.
function toPublicUser(row) {
  if (!row) return null;
  const user = {
    userId: row.user_id,
    name: row.name,
    username: row.username,
    email: row.email,
    phoneNumber: row.phone_number,
    userType: row.user_type,
    address: row.address,
    latitude: row.latitude,
    longitude: row.longitude,
    profilePhoto: row.profile_photo,
    isActive: Boolean(row.is_active),
    createdAt: row.created_at,
  };
  if (row.user_type === 'elderly') {
    user.medicalNotes = row.medical_notes;
    user.emergencyContactName = row.emergency_contact_name;
    user.emergencyContactPhone = row.emergency_contact_phone;
  }
  if (row.user_type === 'caregiver') {
    user.experienceYears = row.experience_years;
    user.specialization = row.specialization;
    user.isAvailable = Boolean(row.is_available);
    user.approvalStatus = row.approval_status;
    user.ratingAvg = row.rating_avg;
    user.ratingCount = row.rating_count;
  }
  if (row.user_type === 'admin') {
    user.adminPermissions = row.admin_permissions;
  }
  return user;
}

module.exports = { toPublicUser };
