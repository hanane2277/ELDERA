// Business logic for UC010 Manage Users and UC019 Approve Caregivers.
const userRepository = require('../../repositories/userRepository');
const notificationRepository = require('../../repositories/notificationRepository');
const { toPublicUser } = require('../../utils/userMapper');
const { errors } = require('../../utils/httpError');
const { pickForRole, missingRequired } = require('../common/roleFields');
const { assertUnique } = require('../auth/auth.service');

async function listUsers(query) {
  const { total, rows } = await userRepository.list(query);
  return {
    users: rows.map(toPublicUser),
    pagination: { page: query.page, pageSize: query.pageSize, total, totalPages: Math.ceil(total / query.pageSize) },
  };
}

async function getUser(userId) {
  const user = await userRepository.findById(userId);
  if (!user) throw errors.notFound('User not found');
  return user;
}

// Admins manage elderly / caregiver / family accounts, not other admins.
async function getManageableUser(userId) {
  const user = await getUser(userId);
  if (user.user_type === 'admin') throw errors.forbidden('Administrator accounts cannot be changed here');
  return user;
}

async function updateUser(userId, input) {
  const user = await getManageableUser(userId);
  const { email, username, ...rest } = input;
  const { allowed, rejected } = pickForRole(user.user_type, rest);
  if (rejected.length > 0) {
    throw errors.badRequest(`These fields do not apply to a ${user.user_type} account: ${rejected.join(', ')}`,
      rejected.map((field) => ({ field, message: 'Not applicable for this role' })));
  }
  const missing = missingRequired(user.user_type, allowed, { partial: true });
  if (missing.length > 0) throw errors.badRequest(missing[0].message, missing);
  // The admin may also correct the e-mail and the username (CR-25); all three must stay unique.
  await assertUnique({ email, username, phoneNumber: allowed.phoneNumber }, user.user_id);
  if (email) allowed.email = email;
  if (username) allowed.username = username;
  return toPublicUser(await userRepository.update(userId, allowed));
}

// UC010 AF1: "delete" deactivates the account (soft delete) so history is kept.
async function setActive(userId, isActive) {
  await getManageableUser(userId);
  return toPublicUser(await userRepository.setActive(userId, isActive));
}

// UC019 Approve / reject a caregiver application, then notify the caregiver.
async function decideCaregiver(userId, { decision, reason }) {
  const user = await getUser(userId);
  if (user.user_type !== 'caregiver') throw errors.badRequest('Only caregiver accounts need approval');
  if (user.approval_status === decision) {
    throw errors.conflict('ALREADY_DECIDED', `This caregiver is already ${decision}`);
  }
  const updated = await userRepository.setApprovalStatus(userId, decision);

  const approved = decision === 'approved';
  await notificationRepository.create({
    userId,
    type: 'approval',
    title: approved ? 'Account approved' : 'Account application rejected',
    message: approved
      ? 'Your caregiver account has been approved. You can now set your availability and receive requests.'
      : `Your caregiver application was not approved.${reason ? ` Reason: ${reason}` : ''}`,
  });
  return toPublicUser(updated);
}

module.exports = { listUsers, getUser, updateUser, setActive, decideCaregiver };
