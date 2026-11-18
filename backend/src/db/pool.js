// Single MySQL connection pool shared by all repositories.
const mysql = require('mysql2/promise');
const env = require('../config/env');

const pool = mysql.createPool({
  host: env.db.host,
  port: env.db.port,
  user: env.db.user,
  password: env.db.password,
  database: env.db.database,
  waitForConnections: true,
  connectionLimit: 10,
  timezone: 'Z',            // all DATETIME values are UTC
  dateStrings: false,
  decimalNumbers: true,     // DECIMAL columns come back as numbers, not strings
});

module.exports = pool;
