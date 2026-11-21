// Starts the HTTP server. Listens on all interfaces so the Android emulator
// (10.0.2.2) and a phone on the same Wi-Fi can reach it.
const env = require('./config/env');
const app = require('./app');
const pool = require('./db/pool');
const { attachSocketServer } = require('./realtime/socket');
const push = require('./notifications/push');

const server = app.listen(env.port, '0.0.0.0', async () => {
  try {
    await pool.query('SELECT 1');
    console.log(`ELDERA API listening on http://localhost:${env.port}  (database: connected)`);
  } catch (e) {
    console.error(`ELDERA API listening on port ${env.port}, but MySQL is NOT reachable: ${e.message}`);
    console.error('Is Docker running?  ->  docker compose up -d');
  }
});

// CR-09 / CR-11: Socket.IO shares the HTTP port; FCM push only when a Firebase key is configured.
console.log(`Real-time chat and notifications: Socket.IO on the same port; FCM push: ${push.isEnabled() ? 'on' : 'off (no Firebase key yet)'}`);
const io = attachSocketServer(server);

// CR-02: every minute, forward offers that have waited too long for an answer.
const requestsService = require('./modules/requests/requests.service');
const offerTimer = setInterval(() => {
  requestsService.expireStaleOffers()
    .then((n) => { if (n) console.log(`Forwarded ${n} unanswered offer(s) to the next caregiver`); })
    .catch((e) => console.error('Offer timeout job failed:', e.message));
}, 60 * 1000);

// CR-39: wellbeing insight and "no news" alerts for every elderly user with family.
const wellbeing = require('./modules/wellbeing/wellbeing.service');
const runWellbeing = () => wellbeing.runChecks()
  .then((n) => { if (n) console.log(`Wellbeing check: ${n} alert(s) sent to families`); })
  .catch((e) => console.error('Wellbeing check failed:', e.message));
const wellbeingTimer = setInterval(runWellbeing, env.wellbeingCheckMinutes * 60 * 1000);
setTimeout(runWellbeing, 10 * 1000);

function shutdown() {
  clearInterval(offerTimer);
  clearInterval(wellbeingTimer);
  io.close();
  server.close(() => pool.end().then(() => process.exit(0)));
}
process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);
