// Routes: /api/medications  (UC004, UC023, CR-07)
// The elderly user works on their own list; family members and caregivers pass ?elderlyId= (or elderlyId in the body).
const express = require('express');
const { z } = require('zod');
const { authenticate, authorize } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { trimmed, optionalText } = require('../common/fields');
const service = require('./medications.service');
const { errors } = require('../../utils/httpError');

const MAX_TIMES = 6;
const time = z.string({ error: 'Time is required' })
  .regex(/^([01]\d|2[0-3]):[0-5]\d$/, 'Time must look like 08:00 (24-hour clock)');

const medicationSchema = z.object({
  elderlyId: z.number().int().positive().optional(),
  name: trimmed(2, 100, 'Medicine name'),
  dosage: trimmed(1, 50, 'Dosage'),
  instructions: optionalText(255, 'Instructions'),
  times: z.array(time, { error: 'Please add at least one time' })
    .min(1, 'Please add at least one time')
    .max(MAX_TIMES, `At most ${MAX_TIMES} times a day`)
    .refine((t) => new Set(t).size === t.length, 'The same time is added twice')
    .transform((t) => [...t].sort()),
});

const logSchema = z.object({
  scheduleId: z.number({ error: 'scheduleId is required' }).int().positive(),
  scheduledFor: z.string({ error: 'scheduledFor is required' })
    .refine((v) => !Number.isNaN(Date.parse(v)), 'scheduledFor is not a valid date and time')
    // A dose is identified to the second (the DATETIME column has no milliseconds; MySQL would round them).
    .transform((v) => { const d = new Date(v); d.setUTCMilliseconds(0); return d; }),
  status: z.enum(['taken', 'missed'], { error: 'Status must be taken or missed' }),
  reminderCount: z.number().int().min(1).max(2).default(1),
  snoozeCount: z.number().int().min(0).max(20).default(0),
});

const listQuery = z.object({
  elderlyId: z.coerce.number().int().positive().optional(),
  days: z.coerce.number().int().min(1, 'days must be 1 to 31').max(31, 'days must be 1 to 31').default(7),
});
const idParam = z.object({ id: z.coerce.number().int().positive('Medicine id must be a positive number') });

// The elderly user always means themselves; other roles must say whose medicines.
const target = (user, elderlyId) => (user.user_type === 'elderly' ? user.user_id : elderlyId);

const router = express.Router();
router.use(authenticate, authorize('elderly', 'family', 'caregiver'));
const needsElderly = (req, res, next) => {
  const elderlyId = target(req.user, req.validatedQuery?.elderlyId ?? req.body?.elderlyId);
  if (!elderlyId) throw errors.badRequest('Please choose the elderly user (elderlyId)');
  req.elderlyId = elderlyId;
  next();
};

router.get('/', validate(listQuery, 'query'), needsElderly, async (req, res) => {
  res.json({ medications: await service.list(req.user, req.elderlyId) });
});
router.get('/history', validate(listQuery, 'query'), needsElderly, async (req, res) => {
  res.json({ history: await service.history(req.user, req.elderlyId, req.validatedQuery.days) });
});
router.post('/', validate(medicationSchema), needsElderly, async (req, res) => {
  res.status(201).json({ message: 'Medicine added', medication: await service.create(req.user, req.elderlyId, req.body) });
});
router.put('/:id', validate(idParam, 'params'), validate(medicationSchema), async (req, res) => {
  res.json({ message: 'Medicine updated', medication: await service.update(req.user, req.params.id, req.body) });
});
router.delete('/:id', validate(idParam, 'params'), async (req, res) => {
  await service.remove(req.user, req.params.id);
  res.json({ message: 'Medicine removed' });
});
// UC004: the elderly user's phone reports "taken" or "missed" for one dose (safe to send twice).
router.post('/logs', authorize('elderly'), validate(logSchema), async (req, res) => {
  res.json({ log: await service.logDose(req.user, req.body) });
});

module.exports = router;
