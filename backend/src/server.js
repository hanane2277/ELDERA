// Starts the HTTP server. Listens on all interfaces so the Android emulator
// (10.0.2.2) and a phone on the same Wi-Fi can reach it.
const env = require('./config/env');
const app = require('./app');
const pool = require('./db/pool');

const server = app.listen(env.port, '0.0.0.0', async () => {
  try {
    await pool.query('SELECT 1');
    console.log(`ELDERA API listening on http://localhost:${env.port}  (database: connected)`);
  } catch (e) {
    console.error(`ELDERA API listening on port ${env.port}, but MySQL is NOT reachable: ${e.message}`);
    console.error('Is Docker running?  ->  docker compose up -d');
  }
});

function shutdown() {
  server.close(() => pool.end().then(() => process.exit(0)));
}
process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);
