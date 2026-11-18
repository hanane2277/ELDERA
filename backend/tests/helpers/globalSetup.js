// Runs once before all tests: (re)creates the `eldera_test` database from the
// same SQL files Docker uses, so tests always run against the real schema.
const path = require('path');
const fs = require('fs');
const mysql = require('mysql2/promise');
require('dotenv').config({ path: path.join(__dirname, '..', '..', '.env') });

module.exports = async () => {
  const testDb = process.env.DB_TEST_NAME || 'eldera_test';
  if (!/^[a-z_]+$/.test(testDb)) throw new Error('Invalid DB_TEST_NAME');

  let conn;
  try {
    conn = await mysql.createConnection({
      host: process.env.DB_HOST,
      port: Number(process.env.DB_PORT || 3306),
      user: 'root',
      password: process.env.DB_ROOT_PASSWORD,
      multipleStatements: true,
    });
  } catch (e) {
    throw new Error(`Cannot connect to MySQL as root (${e.message}). Is Docker running? -> docker compose up -d`);
  }

  await conn.query(`DROP DATABASE IF EXISTS ${testDb}; CREATE DATABASE ${testDb} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`);
  await conn.query(`GRANT ALL PRIVILEGES ON ${testDb}.* TO '${process.env.DB_USER}'@'%'`);
  await conn.query(`USE ${testDb}`);
  const initDir = path.join(__dirname, '..', '..', '..', 'database', 'init');
  for (const file of fs.readdirSync(initDir).filter((f) => f.endsWith('.sql')).sort()) {
    await conn.query(fs.readFileSync(path.join(initDir, file), 'utf8'));
  }
  await conn.end();
};
