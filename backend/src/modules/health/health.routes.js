// Routes: /api/vitals  — blood pressure and blood sugar readings (CR-41).
// The elderly user works on their own readings; family members and caregivers pass ?elderlyId= (or elderlyId in the body).
const express = require('express');
const { z } = require('zod');
const { authenticate, authorize } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { optionalText } = require('../common/fields');
const { errors } = require('../../utils/httpError');
const service = require('./health.service');

const num = (label, min, max) => z.number({ error: `${label} is required` }).int(`${label} must be a whole number`)
  .min(min, `${label} must be ${min} to ${max}`).max(max, `${label} must be ${min} to ${max}`);

const when = z.string().refine((v) => !Number.isNaN(Date.parse(v)), 'measuredAt is not a valid date and time')
  .transform((v) => { const d = new Date(v); d.setUTCMilliseconds(0); return d; })
  .refine((d) => d <= new Date(Date.now() + 5 * 60 * 1000), 'The reading cannot be in the future')
  .optional();

const readingSchema = z.discriminatedUnion('type', [
  z.object({
    type: z.literal('blood_pressure'),
    elderlyId: z.number().int().positive().optional(),
    systolic: num('The top number (systolic)', 50, 260),
    diastolic: num('The bottom number (diastolic)', 30, 160),
    note: optionalText(255, 'Note'),
    measuredAt: when,
  }).refine((r) => r.systolic > r.diastolic, { message: 'The top number must be bigger than the bottom number', path: ['systolic'] }),
  z.object({
    type: z.literal('blood_sugar'),
    elderlyId: z.number().int().positive().optional(),
    sugar: num('Blood sugar', 20, 600),
    sugarContext: z.enum(['fasting', 'after_meal', 'random'], { error: 'Choose before eating, after a meal or random' }).default('random'),
    note: optionalText(255, 'Note'),
    measuredAt: when,
  }),
], { error: 'Type must be blood_pressure or blood_sugar' });

const listQuery = z.object({
  elderlyId: z.coerce.number().int().positive().optional(),
  days: z.coerce.number().int().min(1, 'days must be 1 to 90').max(90, 'days must be 1 to 90').default(30),
});
const idParam = z.object({ id: z.coerce.number().int().positive('Reading id must be a positive number') });

const router = express.Router();
router.use(authenticate, authorize('elderly', 'family', 'caregiver'));
const needsElderly = (req, res, next) => {
  const elderlyId = req.user.user_type === 'elderly' ? req.user.user_id : (req.validatedQuery?.elderlyId ?? req.body?.elderlyId);
  if (!elderlyId) throw errors.badRequest('Please choose the elderly user (elderlyId)');
  req.elderlyId = elderlyId;
  next();
};

router.get('/readings', validate(listQuery, 'query'), needsElderly, async (req, res) => {
  res.json({
    readings: await service.list(req.user, req.elderlyId, req.validatedQuery.days),
    latest: await service.latest(req.elderlyId),
  });
});
router.post('/readings', validate(readingSchema), needsElderly, async (req, res) => {
  const reading = await service.add(req.user, req.elderlyId, req.body);
  const message = reading.status === 'normal' ? 'Saved. This reading is in the normal range.'
    : `Saved. This reading is ${reading.status}${req.user.user_type === 'elderly' ? '; your family has been told' : ''}.`;
  res.status(201).json({ message, reading });
});
router.delete('/readings/:id', validate(idParam, 'params'), async (req, res) => {
  await service.remove(req.user, req.params.id);
  res.json({ message: 'Reading removed' });
});

module.exports = router;
