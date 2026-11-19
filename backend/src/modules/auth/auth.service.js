// Business logic for UC001 Register, UC002 Login and Forgot Password.
const crypto = require('crypto');
const env = require('../../config/env');
const userRepository = require('../../repositories/userRepository');
const passwordResetRepository = require('../../repositories/passwordResetRepository');
const { hashPassword, verifyPassword } = require('../../utils/password');
const { signToken } = require('../../utils/jwt');
const { toPublicUser } = require('../../utils/userMapper');
const { sendMail } = require('../../utils/mailer');
const { errors, HttpError } = require('../../utils/httpError');
const { pickForRole } = require('../common/roleFields');

const MAX_CODE_ATTEMPTS = 5;
const MAX_CODES_PER_HOUR = 5;

// E-mail, username and phone number must each belong to only one account (CR-25).
async function assertUnique({ email, username, phoneNumber }, exceptUserId = null) {
  const checks = [
    ['email', email, userRepository.findByEmail, 'EMAIL_TAKEN', 'An account with this email already exists'],
    ['username', username, userRepository.findByUsername, 'USERNAME_TAKEN', 'This username is already taken'],
    ['phoneNumber', phoneNumber, userRepository.findByPhone, 'PHONE_TAKEN', 'An account with this phone number already exists'],
  ];
  for (const [field, value, find, code, message] of checks) {
    if (value === undefined || value === null) continue;
    const other = await find(value);
    if (other && other.user_id !== exceptUserId) throw errors.conflict(code, message, [{ field, message }]);
  }
}

async function register(input) {
  await assertUnique(input);
  // Role-specific fields of other roles are silently dropped (e.g. medical notes for a caregiver).
  const { allowed } = pickForRole(input.userType, input);
  const created = await userRepository.create({
    ...allowed,
    username: input.username,
    email: input.email,
    userType: input.userType,
    passwordHash: await hashPassword(input.password),
  });
  // UC001: no token is issued; the user is sent to the Login screen.
  return toPublicUser(created);
}

// UC002: log in with e-mail, phone number or username (CR-25).
async function login({ identifier, password }) {
  const user = await userRepository.findByIdentifier(identifier);
  // Same message for "no such account" and "wrong password" (no user enumeration).
  if (!user || !(await verifyPassword(password, user.password_hash))) {
    throw errors.invalidCredentials();
  }
  if (!user.is_active) throw errors.deactivated();
  return { token: signToken(user), user: toPublicUser(user) };
}

const hashCode = (userId, code) =>
  crypto.createHmac('sha256', env.jwt.secret).update(`${userId}:${code}`).digest('hex');

/**
 * Forgot Password step 1 (CR-26): e-mails a 6-digit code, valid for 15 minutes.
 * The answer is the same whether or not the account exists, so the endpoint cannot be used
 * to discover who has an account.
 */
async function forgotPassword({ identifier }) {
  const answer = {
    message: 'If an account with these details exists, a 6-digit code has been sent to its email address.',
  };
  const user = await userRepository.findByIdentifier(identifier);
  if (!user || !user.is_active) return answer;
  if ((await passwordResetRepository.countRecent(user.user_id)) >= MAX_CODES_PER_HOUR) {
    throw new HttpError(429, 'TOO_MANY_CODES', 'Too many codes requested. Please wait an hour and try again.');
  }
  const code = String(crypto.randomInt(0, 1_000_000)).padStart(6, '0');
  await passwordResetRepository.createForUser(user.user_id, hashCode(user.user_id, code), env.resetCodeMinutes);
  await sendMail({
    to: user.email,
    subject: 'Your ELDERA password reset code',
    text: `Hello ${user.name},\n\nYour code to reset your ELDERA password is: ${code}\n\n`
      + `The code is valid for ${env.resetCodeMinutes} minutes. If you did not ask for it, you can ignore this email.`,
  });
  return answer;
}

// Forgot Password step 2: checks the code and sets the new password.
async function resetPassword({ identifier, code, newPassword }) {
  const invalid = () => errors.badRequest('The code is wrong or has expired. Please check it or request a new code.',
    [{ field: 'code', message: 'The code is wrong or has expired' }]);
  const user = await userRepository.findByIdentifier(identifier);
  if (!user || !user.is_active) throw invalid();
  const reset = await passwordResetRepository.findActive(user.user_id);
  if (!reset || reset.attempts >= MAX_CODE_ATTEMPTS) throw invalid();

  const expected = Buffer.from(reset.code_hash, 'hex');
  const given = Buffer.from(hashCode(user.user_id, code), 'hex');
  if (!crypto.timingSafeEqual(expected, given)) {
    await passwordResetRepository.addFailedAttempt(reset.reset_id);
    throw invalid();
  }
  await userRepository.updatePasswordHash(user.user_id, await hashPassword(newPassword));
  await passwordResetRepository.markUsed(reset.reset_id);
  return { message: 'Your password has been changed. Please log in with your new password.' };
}

module.exports = { register, login, forgotPassword, resetPassword, assertUnique };
