// Request validation for UC001 Register and UC002 Login.
const { z, text, trimmed, phone, email, coordinatesTogether, profileFields } = require('../common/fields');
const { checkPasswordPolicy } = require('../../utils/password');

const registerSchema = z.object({
  name: trimmed(2, 100, 'Name'),
  email,
  password: text('Password'),
  confirmPassword: z.string({ error: 'Please confirm your password' }),
  phoneNumber: phone('Phone number'),
  // Admin cannot be chosen here (CR-10): admins are only seeded.
  userType: z.enum(['elderly', 'caregiver', 'family'], { error: 'Role must be elderly, caregiver or family' }),
  ...profileFields,
}).superRefine((data, ctx) => {
  const policyError = checkPasswordPolicy(data.password);
  if (policyError) ctx.addIssue({ code: 'custom', path: ['password'], message: policyError });
  if (data.password !== data.confirmPassword) {
    ctx.addIssue({ code: 'custom', path: ['confirmPassword'], message: 'Passwords do not match' });
  }
  coordinatesTogether(data, ctx);
});

const loginSchema = z.object({
  email: text('Email').trim().toLowerCase().min(1, 'Email is required'),
  password: text('Password').min(1, 'Password is required'),
});

module.exports = { registerSchema, loginSchema };
