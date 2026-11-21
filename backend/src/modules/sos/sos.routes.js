// Routes: /api/sos  (UC003 Emergency SOS, CR-06)
const express = require('express');
const { z } = require('zod');
const { authenticate, authorize } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { optionalText } = require('../common/fields');
const service = require('./sos.service');

const raiseSchema = z.object({
  // The phone sends its GPS position; without GPS the saved home location is used.
  latitude: z.number().min(-90).max(90).optional(),
  longitude: z.number().min(-180).max(180).optional(),
  address: optionalText(255, 'Address'),
}).refine((d) => (d.latitude === undefined) === (d.longitude === undefined), {
  message: 'Latitude and longitude must be provided together', path: ['longitude'],
});
// CR-36: optional GPS position for the preview, as query text.
const previewQuery = z.object({
  latitude: z.coerce.number().min(-90).max(90).optional(),
  longitude: z.coerce.number().min(-180).max(180).optional(),
}).refine((d) => (d.latitude === undefined) === (d.longitude === undefined), {
  message: 'Latitude and longitude must be provided together', path: ['longitude'],
});
const idParam = z.object({ id: z.coerce.number().int().positive('Alert id must be a positive number') });

const router = express.Router();
router.use(authenticate);
const id = validate(idParam, 'params');

router.post('/', authorize('elderly'), validate(raiseSchema), async (req, res) => {
  const result = await service.raise(req.user, req.body);
  res.status(result.alreadyActive ? 200 : 201).json(result);
});
router.get('/preview', authorize('elderly'), validate(previewQuery, 'query'), async (req, res) => {
  res.json(await service.preview(req.user, req.validatedQuery));
});
router.get('/active', authorize('elderly', 'caregiver', 'family'), async (req, res) => res.json(await service.active(req.user)));
router.get('/:id', authorize('elderly', 'caregiver', 'family'), id, async (req, res) => res.json(await service.get(req.user, req.params.id)));
router.post('/:id/cancel', authorize('elderly'), id, async (req, res) => {
  res.json({ message: 'Your alert was cancelled', alert: await service.cancel(req.user, req.params.id) });
});
router.post('/:id/resolve', authorize('caregiver', 'family'), id, async (req, res) => {
  res.json({ message: 'Marked as handled. Thank you!', alert: await service.resolve(req.user, req.params.id) });
});

module.exports = router;
