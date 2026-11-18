// Request validation for UC014 Manage Profile.
const { z, text, trimmed, phone, coordinatesTogether, profileFields, optionalText } = require('../common/fields');
const { checkPasswordPolicy } = require('../../utils/password');

// All fields optional; email and role cannot be changed by the user.
const updateProfileSchema = z.object({
  name: trimmed(2, 100, 'Name').optional(),
  phoneNumber: phone('Phone number').optional(),
  profilePhoto: optionalText(255, 'Profile photo'),
  ...profileFields,
}).superRefine(coordinatesTogether)
  .refine((d) => Object.values(d).some((v) => v !== undefined), { message: 'Nothing to update' });

const changePasswordSchema = z.object({
  currentPassword: text('Current password').min(1, 'Current password is required'),
  newPassword: text('New password'),
  confirmNewPassword: z.string({ error: 'Please confirm your new password' }),
}).superRefine((data, ctx) => {
  const policyError = checkPasswordPolicy(data.newPassword);
  if (policyError) ctx.addIssue({ code: 'custom', path: ['newPassword'], message: policyError });
  if (data.newPassword !== data.confirmNewPassword) {
    ctx.addIssue({ code: 'custom', path: ['confirmNewPassword'], message: 'Passwords do not match' });
  }
});

module.exports = { updateProfileSchema, changePasswordSchema };
