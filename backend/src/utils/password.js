// Password hashing (bcrypt) and the password policy from CR-10.
const bcrypt = require('bcryptjs');
const env = require('../config/env');

const PASSWORD_MIN = 8;
const PASSWORD_MAX = 72; // bcrypt only uses the first 72 bytes

// Returns null when valid, otherwise a human-readable reason.
function checkPasswordPolicy(password) {
  if (typeof password !== 'string') return 'Password is required';
  if (password.length > 0 && password !== password.trim()) return 'Password cannot start or end with a space';
  if (password.length < PASSWORD_MIN) return `Password must be at least ${PASSWORD_MIN} characters`;
  if (Buffer.byteLength(password, 'utf8') > PASSWORD_MAX) return `Password must be at most ${PASSWORD_MAX} characters`;
  if (!/[A-Za-z]/.test(password)) return 'Password must contain at least one letter';
  if (!/[0-9]/.test(password)) return 'Password must contain at least one digit';
  return null;
}

const hashPassword = (plain) => bcrypt.hash(plain, env.bcryptCost);
const verifyPassword = (plain, hash) => bcrypt.compare(plain, hash);

module.exports = { checkPasswordPolicy, hashPassword, verifyPassword, PASSWORD_MIN, PASSWORD_MAX };
