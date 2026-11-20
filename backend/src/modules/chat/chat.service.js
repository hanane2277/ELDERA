// UC011 Chat (CR-09): history over REST, delivery in real time over Socket.IO, messages stored in MySQL.
const chatRepository = require('../../repositories/chatRepository');
const notifier = require('../../notifications/notifier');
const hub = require('../../realtime/hub');
const { errors } = require('../../utils/httpError');

const MAX_LENGTH = 1000;

const toPublic = (m) => ({
  messageId: m.message_id, senderId: m.sender_id, receiverId: m.receiver_id, content: m.content, sentAt: m.sent_at, isRead: Boolean(m.is_read),
});

async function contacts(user) {
  const list = await chatRepository.contactsOf(user);
  const { last, unread } = await chatRepository.summaries(user.user_id);
  return list
    .map((c) => {
      const m = last.get(c.userId);
      return { ...c, lastMessage: m?.content ?? null, lastMessageAt: m?.sent_at ?? null, lastFromMe: m ? m.sender_id === user.user_id : false, unread: unread.get(c.userId) ?? 0 };
    })
    // Recent conversations first, then people you have not written to yet (by name).
    .sort((a, b) => (b.lastMessageAt?.getTime?.() ?? 0) - (a.lastMessageAt?.getTime?.() ?? 0) || a.name.localeCompare(b.name));
}

async function assertContact(user, otherId) {
  const contact = (await chatRepository.contactsOf(user)).find((c) => c.userId === otherId);
  if (!contact) throw errors.forbidden('You can only chat with your family, your caregivers or the people you care for');
  return contact;
}

/** Opening a conversation marks the other person's messages as read (and tells them). */
async function history(user, otherId, { beforeId, limit }) {
  const contact = await assertContact(user, otherId);
  const messages = await chatRepository.conversation(user.user_id, otherId, { beforeId, limit });
  if (await chatRepository.markRead(user.user_id, otherId)) hub.emitToUser(otherId, 'chat:read', { readerId: user.user_id });
  return { contact, messages: messages.map(toPublic) };
}

async function send(user, otherId, content) {
  const text = String(content ?? '').trim();
  if (!text) throw errors.badRequest('Please write a message');
  if (text.length > MAX_LENGTH) throw errors.badRequest(`A message can have at most ${MAX_LENGTH} characters`);
  await assertContact(user, otherId);
  const message = toPublic(await chatRepository.create(user.user_id, otherId, text));
  // Both sides (all their phones) see the message at once; the receiver also gets a notification / push.
  hub.emitToUser(otherId, 'chat:message', message);
  hub.emitToUser(user.user_id, 'chat:message', message);
  notifier.deliver(otherId, {
    type: 'chat', title: user.name, message: text.length > 120 ? `${text.slice(0, 117)}...` : text, relatedId: user.user_id, sentAt: new Date().toISOString(),
  });
  return message;
}

async function markRead(user, otherId) {
  await assertContact(user, otherId);
  if (await chatRepository.markRead(user.user_id, otherId)) hub.emitToUser(otherId, 'chat:read', { readerId: user.user_id });
}

module.exports = { contacts, history, send, markRead, MAX_LENGTH };
