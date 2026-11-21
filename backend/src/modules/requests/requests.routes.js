// Routes: /api/requests (Sprint 2) and /api/caregivers/me/... (caregiver availability).
const express = require('express');
const { authenticate, authorize, requireApprovedCaregiver } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const {
  createRequestSchema, requestIdParam, selectCaregiverSchema, ratingSchema, availabilitySchema,
} = require('./requests.schemas');
const service = require('./requests.service');

const requests = express.Router();
requests.use(authenticate);

const elderly = authorize('elderly');
const caregiver = [authorize('caregiver'), requireApprovedCaregiver];
const id = validate(requestIdParam, 'params');

// UC005 / UC006 (+ UC007 recommendation in the response)
requests.post('/', elderly, validate(createRequestSchema), async (req, res) => {
  res.status(201).json(await service.createRequest(req.user, req.body));
});

// UC012 View Request Status (elderly: my requests; caregiver: my schedule)
requests.get('/', authorize('elderly', 'caregiver'), async (req, res) => {
  res.json({ requests: await service.listMine(req.user) });
});

// UC009: requests waiting for this caregiver's answer ("New Requests")
requests.get('/offers', caregiver, async (req, res) => {
  res.json({ requests: await service.listOffers(req.user) });
});

requests.get('/:id', id, async (req, res) => {
  res.json({ request: await service.getRequest(req.user, req.params.id) });
});

// UC007 recommendation list, and "search again" for a pending request
requests.get('/:id/recommendations', elderly, id, async (req, res) => {
  res.json({ recommendations: await service.getRecommendations(req.user, req.params.id) });
});
requests.post('/:id/recommendations', elderly, id, async (req, res) => {
  res.json(await service.refreshRecommendations(req.user, req.params.id));
});

// UC005 step 6: choose a caregiver from the Top-5
requests.post('/:id/select', elderly, id, validate(selectCaregiverSchema), async (req, res) => {
  const request = await service.selectCaregiver(req.user, req.params.id, req.body.caregiverId);
  res.json({ message: 'Your request was sent to the caregiver. We will tell you when they answer.', request });
});

// UC013 Cancel Request
requests.post('/:id/cancel', elderly, id, async (req, res) => {
  res.json({ message: 'Your request was cancelled', request: await service.cancelRequest(req.user, req.params.id) });
});

// UC022 Rate Caregiver (CR-38: the elderly user or an approved family member, once per request)
requests.post('/:id/rating', authorize('elderly', 'family'), id, validate(ratingSchema), async (req, res) => {
  res.json({ message: 'Thank you for your rating', request: await service.rateCaregiver(req.user, req.params.id, req.body) });
});

// UC009 Respond to Requests
requests.post('/:id/accept', ...caregiver, id, async (req, res) => {
  res.json({ message: 'You accepted the request', request: await service.acceptOffer(req.user, req.params.id) });
});
requests.post('/:id/decline', ...caregiver, id, async (req, res) => {
  res.json(await service.declineOffer(req.user, req.params.id));
});

// UC021 Update Service Progress
requests.post('/:id/start', ...caregiver, id, async (req, res) => {
  res.json({ message: 'Service started', request: await service.updateProgress(req.user, req.params.id, 'start') });
});
requests.post('/:id/complete', ...caregiver, id, async (req, res) => {
  res.json({ message: 'Service completed', request: await service.updateProgress(req.user, req.params.id, 'complete') });
});

// Caregiver availability switch (filter of the recommendation, CR-04)
const caregivers = express.Router();
caregivers.use(authenticate, ...caregiver);
caregivers.put('/me/availability', validate(availabilitySchema), async (req, res) => {
  const user = await service.setAvailability(req.user, req.body);
  res.json({ message: user.isAvailable ? 'You are now available for requests' : 'You are now unavailable', user });
});

module.exports = { requests, caregivers };
