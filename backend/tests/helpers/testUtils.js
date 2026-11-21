// Shared helpers for the API tests.
const path = require('path');
const fs = require('fs');
const request = require('supertest');
const app = require('../../src/app');
const pool = require('../../src/db/pool');

const ADMIN = { email: 'admin@eldera.test', password: 'Admin@12345' }; // from database/init/02_seed_admin.sql
const PASSWORD = 'Secret123';

const TABLES = ['health_reading', 'wellbeing_alert', 'mood_checkin', 'password_reset', 'device_token', 'chat_message', 'notification', 'medication_log', 'medication_schedule',
  'medication', 'sos_alert', 'caregiver_rating', 'caregiver_recommendation', 'service_request',
  'family_link', 'users'];

// Empties every table and re-inserts the admin seed, so each test file starts clean.
async function resetDb() {
  const conn = await pool.getConnection();
  try {
    await conn.query('SET FOREIGN_KEY_CHECKS = 0');
    for (const t of TABLES) await conn.query(`TRUNCATE TABLE ${t}`);
    await conn.query('SET FOREIGN_KEY_CHECKS = 1');
    const seed = fs.readFileSync(path.join(__dirname, '..', '..', '..', 'database', 'init', '02_seed_admin.sql'), 'utf8');
    const insert = seed.slice(seed.indexOf('INSERT'));
    await conn.query(insert);
  } finally {
    conn.release();
  }
}

let counter = 0;
function newUserData(userType = 'elderly', overrides = {}) {
  counter += 1;
  const base = {
    name: `Test ${userType} ${counter}`,
    username: `${userType}${counter}`,
    email: `${userType}${counter}@test.local`,
    password: PASSWORD,
    confirmPassword: PASSWORD,
    phoneNumber: `0770${String(1000000 + counter)}`, // phone numbers are unique (CR-25)
    userType,
    address: '123 Main Street',
  };
  if (userType === 'caregiver') Object.assign(base, { experienceYears: 5, specialization: 'Elderly care', latitude: 35.5617, longitude: 45.4329 });
  if (userType === 'elderly') Object.assign(base, { medicalNotes: 'Diabetes', emergencyContactName: 'John', emergencyContactPhone: '07709998888' });
  return { ...base, ...overrides };
}

async function register(userType = 'elderly', overrides = {}) {
  const data = newUserData(userType, overrides);
  const res = await request(app).post('/api/auth/register').send(data);
  if (res.status !== 201) throw new Error(`register failed: ${res.status} ${JSON.stringify(res.body)}`);
  return { ...res.body.user, password: data.password };
}

async function login(identifier, password = PASSWORD) {
  const res = await request(app).post('/api/auth/login').send({ identifier, password });
  if (res.status !== 200) throw new Error(`login failed: ${res.status} ${JSON.stringify(res.body)}`);
  return res.body.token;
}

async function registerAndLogin(userType = 'elderly', overrides = {}) {
  const user = await register(userType, overrides);
  return { user, token: await login(user.email, user.password) };
}

const adminToken = () => login(ADMIN.email, ADMIN.password);
const auth = (token) => ({ Authorization: `Bearer ${token}` });

module.exports = { app, pool, request, resetDb, newUserData, register, login, registerAndLogin, adminToken, auth, ADMIN, PASSWORD };
