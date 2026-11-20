// One place that delivers a notification (UC017, CR-11):
//   1. stored in the `notification` table  -> the in-app list always works, even if a push was missed;
//   2. sent with Socket.IO to the user's connected phones -> shown at once as a phone notification;
//   3. sent with FCM -> reaches the phone even when the app is closed (once Firebase is configured).
const notificationRepository = require('../repositories/notificationRepository');
const hub = require('../realtime/hub');
const push = require('./push');

/** Stores and delivers a notification. Delivery problems never break the action that caused it. */
async function send(userId, { type, title, message, relatedId = null }) {
  const notificationId = await notificationRepository.create({ userId, type, title, message, relatedId });
  const payload = { notificationId, type, title, message, relatedId, sentAt: new Date().toISOString() };
  deliver(userId, payload);
  return notificationId;
}

/** Delivers without storing (chat messages: the conversation itself is the record). */
function deliver(userId, payload) {
  hub.emitToUser(userId, 'notification', payload);
  push.sendToUser(userId, payload).catch(() => {});
}

/** Sends the same notification to several users. */
async function sendMany(userIds, notification) {
  for (const id of [...new Set(userIds)]) await send(id, notification);
}

module.exports = { send, sendMany, deliver };
