// Routes: /api/users  (UC014 Manage Profile — every logged-in role)
const express = require('express');
const { authenticate } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { toPublicUser } = require('../../utils/userMapper');
const { updateProfileSchema, changePasswordSchema } = require('./users.schemas');
const usersService = require('./users.service');
const notificationRepository = require('../../repositories/notificationRepository');
const deviceTokenRepository = require('../../repositories/deviceTokenRepository');
const { z } = require('zod');
const { text } = require('../common/fields');

const deviceSchema = z.object({ token: text('Device token').trim().min(20, 'Device token is not valid').max(255, 'Device token is not valid') });

const router = express.Router();
router.use(authenticate);

router.get('/me', (req, res) => {
  res.json({ user: toPublicUser(req.user) });
});

router.put('/me', validate(updateProfileSchema), async (req, res) => {
  const user = await usersService.updateProfile(req.user, req.body);
  res.json({ message: 'Profile updated successfully', user });
});

router.put('/me/password', validate(changePasswordSchema), async (req, res) => {
  await usersService.changePassword(req.user, req.body);
  res.json({ message: 'Password changed successfully' });
});

// In-app notification list (UC017). Push delivery: src/notifications/notifier.js
router.get('/me/notifications', async (req, res) => {
  const rows = await notificationRepository.listForUser(req.user.user_id);
  res.json({
    notifications: rows.map((n) => ({
      notificationId: n.notification_id,
      type: n.type,
      title: n.title,
      message: n.message,
      relatedId: n.related_id,
      isRead: Boolean(n.is_read),
      sentAt: n.sent_at,
    })),
    unread: rows.filter((n) => !n.is_read).length,
  });
});

router.get('/me/notifications/unread-count', async (req, res) => {
  res.json({ unread: await notificationRepository.countUnread(req.user.user_id) });
});

router.post('/me/notifications/read', async (req, res) => {
  await notificationRepository.markAllRead(req.user.user_id);
  res.json({ message: 'All notifications marked as read' });
});

// FCM device tokens (CR-11): the phone registers after login and removes its token on logout.
router.post('/me/devices', validate(deviceSchema), async (req, res) => {
  await deviceTokenRepository.save(req.user.user_id, req.body.token);
  res.json({ message: 'Device registered' });
});

router.delete('/me/devices', validate(deviceSchema), async (req, res) => {
  await deviceTokenRepository.remove(req.user.user_id, req.body.token);
  res.json({ message: 'Device removed' });
});

module.exports = router;
