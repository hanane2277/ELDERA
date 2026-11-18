// Business logic for UC001 Register and UC002 Login.
const userRepository = require('../../repositories/userRepository');
const { hashPassword, verifyPassword } = require('../../utils/password');
const { signToken } = require('../../utils/jwt');
const { toPublicUser } = require('../../utils/userMapper');
const { errors } = require('../../utils/httpError');
const { pickForRole } = require('../common/roleFields');

async function register(input) {
  if (await userRepository.findByEmail(input.email)) {
    throw errors.conflict('EMAIL_TAKEN', 'An account with this email already exists');
  }
  // Role-specific fields of other roles are silently dropped (e.g. medical notes for a caregiver).
  const { allowed } = pickForRole(input.userType, input);
  const created = await userRepository.create({
    ...allowed,
    email: input.email,
    userType: input.userType,
    passwordHash: await hashPassword(input.password),
  });
  // UC001: no token is issued — the user is sent to the Login screen.
  return toPublicUser(created);
}

async function login({ email, password }) {
  const user = await userRepository.findByEmail(email);
  // Same message for "no such email" and "wrong password" (no user enumeration).
  if (!user || !(await verifyPassword(password, user.password_hash))) {
    throw errors.invalidCredentials();
  }
  if (!user.is_active) throw errors.deactivated();
  return { token: signToken(user), user: toPublicUser(user) };
}

module.exports = { register, login };
