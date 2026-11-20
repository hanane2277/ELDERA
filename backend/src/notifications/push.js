// Firebase Cloud Messaging push (UC017, CR-11).
// FCM is switched on only when FCM_SERVICE_ACCOUNT points to the Firebase service-account JSON file.
// Without it (development before the Firebase project exists, and the automated tests) pushes are skipped;
// users still get every notification in the app (stored list + Socket.IO + local notification on the phone).
const fs = require('fs');
const env = require('../config/env');
const deviceTokenRepository = require('../repositories/deviceTokenRepository');

let messaging = null;
let initialised = false;

function getMessaging() {
  if (initialised) return messaging;
  initialised = true;
  const file = env.fcm.serviceAccountPath;
  if (!file) return null;
  if (!fs.existsSync(file)) {
    console.warn(`FCM disabled: service-account file not found at ${file}`);
    return null;
  }
  try {
    // Loaded lazily (modular firebase-admin API) so the server starts quickly when FCM is not configured.
    const { initializeApp, cert } = require('firebase-admin/app');
    const { getMessaging: messagingFor } = require('firebase-admin/messaging');
    const app = initializeApp({ credential: cert(JSON.parse(fs.readFileSync(file, 'utf8'))) }, 'eldera');
    messaging = messagingFor(app);
  } catch (e) {
    console.warn(`FCM disabled: ${e.message}`);
    messaging = null;
  }
  return messaging;
}

const isEnabled = () => Boolean(getMessaging());

/**
 * Sends a push to every device of the user. Data-only message, so the app itself builds the notification
 * (same look with or without FCM, and SOS can use its own loud channel). Never throws.
 */
async function sendToUser(userId, data) {
  const m = getMessaging();
  if (!m) return 0;
  const tokens = await deviceTokenRepository.listForUser(userId);
  if (!tokens.length) return 0;
  const strings = Object.fromEntries(Object.entries(data).filter(([, v]) => v !== null && v !== undefined).map(([k, v]) => [k, String(v)]));
  try {
    const res = await m.sendEachForMulticast({ tokens, data: strings, android: { priority: 'high' } });
    // Remove tokens of uninstalled apps so they are not tried again.
    const dead = res.responses
      .map((r, i) => (!r.success && /registration-token-not-registered|invalid-registration-token/.test(r.error?.code || '') ? tokens[i] : null))
      .filter(Boolean);
    if (dead.length) await deviceTokenRepository.removeTokens(dead);
    return res.successCount;
  } catch (e) {
    console.error('FCM push failed:', e.message);
    return 0;
  }
}

module.exports = { sendToUser, isEnabled };
