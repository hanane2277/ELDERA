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
};

if (env.jwt.secret.length < 32) {
  throw new Error('JWT_SECRET must be at least 32 characters long');
}

module.exports = env;
