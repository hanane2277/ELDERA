// Request validation for UC001 Register, UC002 Login and Forgot Password.
const { z, text, trimmed, phone, email, username, identifier, coordinatesTogether, profileFields } = require('../common/fields');
const { missingRequired } = require('../common/roleFields');
const { checkPasswordPolicy } = require('../../utils/password');

const newPasswordChecks = (passwordKey, confirmKey) => (data, ctx) => {
  const policyError = checkPasswordPolicy(data[passwordKey]);
  if (policyError) ctx.addIssue({ code: 'custom', path: [passwordKey], message: policyError });
  if (data[passwordKey] !== data[confirmKey]) {
    ctx.addIssue({ code: 'custom', path: [confirmKey], message: 'Passwords do not match' });
  }
};

const registerSchema = z.object({
  name: trimmed(2, 100, 'Name'),
  username,
  email,
  password: text('Password'),
  confirmPassword: z.string({ error: 'Please confirm your password' }),
  phoneNumber: phone('Phone number'),
  // Admin cannot be chosen here (CR-10): admins are only seeded.
  userType: z.enum(['elderly', 'caregiver', 'family'], { error: 'Role must be elderly, caregiver or family' }),
  ...profileFields,
}).superRefine((data, ctx) => {
  newPasswordChecks('password', 'confirmPassword')(data, ctx);
  coordinatesTogether(data, ctx);
  // Every field is required except the elderly user's emergency contact name (CR-27).
  for (const { field, message } of missingRequired(data.userType, data)) {
    ctx.addIssue({ code: 'custom', path: [field], message });
  }
});

// Older app versions sent { email, password }; both forms are accepted.
const loginSchema = z.preprocess(
  (body) => (body && body.identifier === undefined && body.email !== undefined ? { ...body, identifier: body.email } : body),
  z.object({
    identifier,
    password: text('Password').min(1, 'Password is required'),
  }),
);

const forgotPasswordSchema = z.object({ identifier });

const resetPasswordSchema = z.object({
  identifier,
  code: text('Code').trim().refine((v) => /^[0-9]{6}$/.test(v), 'The code has 6 digits'),
  newPassword: text('New password'),
  confirmNewPassword: z.string({ error: 'Please confirm your new password' }),
}).superRefine(newPasswordChecks('newPassword', 'confirmNewPassword'));

module.exports = { registerSchema, loginSchema, forgotPasswordSchema, resetPasswordSchema };
