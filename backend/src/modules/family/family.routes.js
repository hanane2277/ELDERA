// Routes: /api/links (UC018, UC024, CR-08) and /api/family (UC008 family dashboard)
const express = require('express');
const { z } = require('zod');
const { authenticate, authorize } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { identifier, trimmed } = require('../common/fields');
const service = require('./family.service');

const linkSchema = z.object({
  identifier,
  relationship: trimmed(2, 50, 'Relationship'),
});
const answerSchema = z.object({ decision: z.enum(['approved', 'rejected'], { error: 'Decision must be approved or rejected' }) });
const idParam = z.object({ id: z.coerce.number().int().positive('Id must be a positive number') });

const links = express.Router();
links.use(authenticate);
const id = validate(idParam, 'params');

links.post('/', authorize('family'), validate(linkSchema), async (req, res) => {
  res.status(201).json({ message: 'Request sent. You will be told when it is answered.', link: await service.requestLink(req.user, req.body) });
});
links.get('/', authorize('family', 'elderly'), async (req, res) => res.json({ links: await service.list(req.user) }));
links.post('/:id/answer', authorize('elderly'), id, validate(answerSchema), async (req, res) => {
  const link = await service.respond(req.user, req.params.id, req.body.decision);
  res.json({ message: req.body.decision === 'approved' ? `${link.person.name} can now follow your care` : 'Request declined', link });
});
links.delete('/:id', authorize('family', 'elderly'), id, async (req, res) => {
  await service.removeLink(req.user, req.params.id);
  res.json({ message: 'Link removed' });
});

const family = express.Router();
family.use(authenticate, authorize('family'));
family.get('/elderly/:id/overview', id, async (req, res) => res.json(await service.overview(req.user, req.params.id)));

module.exports = { links, family };
