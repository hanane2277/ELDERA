// CR-43 cloud start-up: on an empty database (first deploy) create every table and load the demo data from
// cloud/eldera-dump.sql (a copy of the development database). Does nothing when the tables already exist.
const fs = require('fs');
const path = require('path');
const mysql = require('mysql2/promise');
const env = require('../src/config/env');

(async () => {
  const conn = await mysql.createConnection({ ...env.db, multipleStatements: true });
  try {
    const [rows] = await conn.query("SHOW TABLES LIKE 'users'");
    if (rows.length) { console.log('init-db: database already set up'); return; }
    const file = path.join(__dirname, '..', 'cloud', 'eldera-dump.sql');
    if (!fs.existsSync(file)) { console.error('init-db: no cloud/eldera-dump.sql, database left empty'); process.exitCode = 1; return; }
    await conn.query(fs.readFileSync(file, 'utf8'));
    const [[u]] = await conn.query('SELECT COUNT(*) AS n FROM users');
    console.log(`init-db: database created (${u.n} users)`);
  } finally {
    await conn.end();
  }
})().catch((e) => { console.error('init-db failed:', e.message); process.exit(1); });
