// Routes: /api/chat  (UC011, CR-09). Sending also works over Socket.IO ("chat:send"); both use chat.service.
const express = require('express');
const { z } = require('zod');
const { authenticate, authorize, requireApprovedCaregiver } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { text } = require('../common/fields');
const service = require('./chat.service');

const userParam = z.object({ userId: z.coerce.number().int().positive('User id must be a positive number') });
const historyQuery = z.object({
  before: z.coerce.number().int().positive().optional(),
  limit: z.coerce.number().int().min(1).max(100).default(50),
});
const sendSchema = z.object({ content: text('Message') });

const router = express.Router();
router.use(authenticate, authorize('elderly', 'caregiver', 'family'), requireApprovedCaregiver);
const user = validate(userParam, 'params');

router.get('/contacts', async (req, res) => res.json({ contacts: await service.contacts(req.user) }));
router.get('/:userId/messages', user, validate(historyQuery, 'query'), async (req, res) => {
  res.json(await service.history(req.user, req.params.userId, { beforeId: req.validatedQuery.before ?? null, limit: req.validatedQuery.limit }));
});
router.post('/:userId/messages', user, validate(sendSchema), async (req, res) => {
  res.status(201).json({ message: await service.send(req.user, req.params.userId, req.body.content) });
});
router.post('/:userId/read', user, async (req, res) => {
  await service.markRead(req.user, req.params.userId);
  res.json({ message: 'Marked as read' });
});

module.exports = router;
