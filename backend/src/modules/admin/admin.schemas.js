// Request validation for UC010 Manage Users and UC019 Approve Caregivers.
const { z, trimmed, phone, email, username, coordinatesTogether, profileFields } = require('../common/fields');

const listUsersQuery = z.object({
  userType: z.enum(['elderly', 'caregiver', 'family', 'admin'], { error: 'Unknown user type' }).optional(),
  approvalStatus: z.enum(['pending', 'approved', 'rejected'], { error: 'Unknown approval status' }).optional(),
  isActive: z.enum(['true', 'false']).transform((v) => v === 'true').optional(),
  search: z.string().trim().max(100).optional(),
  page: z.coerce.number().int().min(1).default(1),
  pageSize: z.coerce.number().int().min(1).max(100).default(20),
});

const userIdParam = z.object({
  id: z.coerce.number({ error: 'User id must be a number' }).int().positive('User id must be a positive number'),
});

// Admin may also correct the e-mail address and username; role cannot be changed.
const adminUpdateUserSchema = z.object({
  name: trimmed(2, 100, 'Name').optional(),
  email: email.optional(),
  username: username.optional(),
  phoneNumber: phone('Phone number').optional(),
  ...profileFields,
}).superRefine(coordinatesTogether)
  .refine((d) => Object.values(d).some((v) => v !== undefined), { message: 'Nothing to update' });

const approvalSchema = z.object({
  decision: z.enum(['approved', 'rejected'], { error: 'Decision must be approved or rejected' }),
  reason: z.string().trim().max(255, 'Reason must be at most 255 characters').optional(),
});

module.exports = { listUsersQuery, userIdParam, adminUpdateUserSchema, approvalSchema };
