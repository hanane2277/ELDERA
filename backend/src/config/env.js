// Loads and validates environment variables once, at start-up.
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '..', '..', '.env') });

function required(name) {
  const value = process.env[name];
  if (value === undefined || value === '') {
    throw new Error(`Missing required environment variable: ${name} (see backend/.env.example)`);
  }
  return value;
}

const env = {
  nodeEnv: process.env.NODE_ENV || 'development',
  port: Number(process.env.PORT || 3000),
  db: {
    host: required('DB_HOST'),
    port: Number(process.env.DB_PORT || 3306),
    user: required('DB_USER'),
    password: required('DB_PASSWORD'),
    database: required('DB_NAME'),
  },
  jwt: {
    secret: required('JWT_SECRET'),
    expiresIn: process.env.JWT_EXPIRES_IN || '7d',
  },
  bcryptCost: Number(process.env.BCRYPT_COST || 12),
  loginRateLimit: Number(process.env.LOGIN_RATE_LIMIT || 10),
  // Forgot Password (CR-26): minutes a reset code stays valid.
  resetCodeMinutes: Number(process.env.RESET_CODE_MINUTES || 15),
  // Sprint 2 (CR-02): an offer without an answer is forwarded to the next caregiver after this many minutes.
  offerTimeoutMinutes: Number(process.env.OFFER_TIMEOUT_MINUTES || 30),
  // CR-39: how often the wellbeing check runs, and the hour (local time) after which a day with no news is reported.
  wellbeingCheckMinutes: Number(process.env.WELLBEING_CHECK_MINUTES || 15),
  noNewsHour: Number(process.env.NO_NEWS_HOUR || 12),
  // Firebase Cloud Messaging (CR-11). Path to the Firebase service-account JSON; empty = push switched off.
  fcm: {
    serviceAccountPath: process.env.FCM_SERVICE_ACCOUNT
      ? path.resolve(__dirname, '..', '..', '..', process.env.FCM_SERVICE_ACCOUNT) : null,
  },
  // E-mail. Without SMTP_HOST, e-mails are printed in the server console (development).
  mail: {
    from: process.env.MAIL_FROM || 'ELDERA <no-reply@eldera.local>',
    smtp: process.env.SMTP_HOST ? {
      host: process.env.SMTP_HOST,
      port: Number(process.env.SMTP_PORT || 587),
      secure: process.env.SMTP_SECURE === 'true',
      auth: process.env.SMTP_USER ? { user: process.env.SMTP_USER, pass: process.env.SMTP_PASS } : undefined,
    } : null,
  },
};

if (env.jwt.secret.length < 32) {
  throw new Error('JWT_SECRET must be at least 32 characters long');
}

module.exports = env;
