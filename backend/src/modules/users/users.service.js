// Business logic for UC014 Manage Profile.
const userRepository = require('../../repositories/userRepository');
const { hashPassword, verifyPassword } = require('../../utils/password');
const { toPublicUser } = require('../../utils/userMapper');
const { errors } = require('../../utils/httpError');
const { pickForRole } = require('../common/roleFields');

async function updateProfile(user, input) {
  const { allowed, rejected } = pickForRole(user.user_type, input);
  if (rejected.length > 0) {
    throw errors.badRequest(`These fields cannot be changed for your role: ${rejected.join(', ')}`,
      rejected.map((field) => ({ field, message: 'Not allowed for this role' })));
  }
  const updated = await userRepository.update(user.user_id, allowed);
  return toPublicUser(updated);
}

async function changePassword(user, { currentPassword, newPassword }) {
  if (!(await verifyPassword(currentPassword, user.password_hash))) {
    throw errors.badRequest('Current password is incorrect', [{ field: 'currentPassword', message: 'Current password is incorrect' }]);
  }
  await userRepository.updatePasswordHash(user.user_id, await hashPassword(newPassword));
}

module.exports = { updateProfile, changePassword };
