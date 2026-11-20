// Routes: /api/admin  — administrator only (RBAC)
const express = require('express');
const { authenticate, authorize } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const { toPublicUser } = require('../../utils/userMapper');
const { listUsersQuery, userIdParam, adminUpdateUserSchema, approvalSchema } = require('./admin.schemas');
const adminService = require('./admin.service');
const { z } = require('zod');
const monitoringRepository = require('../../repositories/monitoringRepository');
const { toPublicRequest } = require('../requests/requests.service');

const listRequestsQuery = z.object({
  status: z.enum(monitoringRepository.STATUSES, { error: 'Unknown request status' }).optional(),
  requestType: z.enum(['service', 'companionship'], { error: 'Request type must be service or companionship' }).optional(),
  search: z.string().trim().max(100).optional(),
  page: z.coerce.number().int().min(1).default(1),
  pageSize: z.coerce.number().int().min(1).max(100).default(20),
});

const router = express.Router();
router.use(authenticate, authorize('admin'));

// UC010 Manage Users
router.get('/users', validate(listUsersQuery, 'query'), async (req, res) => {
  res.json(await adminService.listUsers(req.validatedQuery));
});

router.get('/users/:id', validate(userIdParam, 'params'), async (req, res) => {
  res.json({ user: toPublicUser(await adminService.getUser(req.params.id)) });
});

router.put('/users/:id', validate(userIdParam, 'params'), validate(adminUpdateUserSchema), async (req, res) => {
  const user = await adminService.updateUser(req.params.id, req.body);
  res.json({ message: 'User updated successfully', user });
});

router.patch('/users/:id/deactivate', validate(userIdParam, 'params'), async (req, res) => {
  const user = await adminService.setActive(req.params.id, false);
  res.json({ message: 'User account deactivated', user });
});

router.patch('/users/:id/activate', validate(userIdParam, 'params'), async (req, res) => {
  const user = await adminService.setActive(req.params.id, true);
  res.json({ message: 'User account activated', user });
});

// UC019 Approve Caregivers
router.get('/caregivers/pending', async (req, res) => {
  const result = await adminService.listUsers({ userType: 'caregiver', approvalStatus: 'pending', page: 1, pageSize: 100 });
  res.json({ caregivers: result.users });
});

router.patch('/caregivers/:id/approval', validate(userIdParam, 'params'), validate(approvalSchema), async (req, res) => {
  const caregiver = await adminService.decideCaregiver(req.params.id, req.body);
  res.json({ message: `Caregiver ${req.body.decision}`, caregiver });
});

// UC020 Monitor Requests: all service and companionship requests, filtered by status / type / name.
// Details use GET /api/requests/:id (admins may read every request).
router.get('/requests', validate(listRequestsQuery, 'query'), async (req, res) => {
  const q = req.validatedQuery;
  const [{ rows, total }, counts] = await Promise.all([monitoringRepository.listRequests(q), monitoringRepository.countByStatus()]);
  res.json({
    requests: rows.map((r) => toPublicRequest(r, req.user)),
    pagination: { page: q.page, pageSize: q.pageSize, total, totalPages: Math.max(1, Math.ceil(total / q.pageSize)) },
    counts,
  });
});

module.exports = router;
