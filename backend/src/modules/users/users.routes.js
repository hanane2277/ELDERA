// Routes: /api/users  (UC014 Manage Profile — every logged-in role)
const express = require('express');
const { authenticate } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { toPublicUser } = require('../../utils/userMapper');
const { updateProfileSchema, changePasswordSchema } = require('./users.schemas');
const usersService = require('./users.service');
const notificationRepository = require('../../repositories/notificationRepository');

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

// In-app notification list (UC017 — push delivery added in Sprint 3)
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
  });
});

module.exports = router;
