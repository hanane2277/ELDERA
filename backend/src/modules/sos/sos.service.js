// UC003 Emergency SOS (CR-06): raise, cancel and resolve an alert.
// Recipients: (1) caregivers working for the elderly user now (assigned / in progress),
// (2) approved, available caregivers within 10 km, (3) approved linked family members.
const sosRepository = require('../../repositories/sosRepository');
const notificationRepository = require('../../repositories/notificationRepository');
const familyRepository = require('../../repositories/familyRepository');
const userRepository = require('../../repositories/userRepository');
const notifier = require('../../notifications/notifier');
const { haversineKm, RADIUS_KM } = require('../requests/recommendation');
const { errors } = require('../../utils/httpError');

const NOBODY_MESSAGE = 'We could not reach anyone. Please call emergency services or your emergency contact now.';

/** Who should hear about this alert, with the reason (shown to the elderly user). */
async function findRecipients(elderlyId, latitude, longitude) {
  const reasons = new Map(); // userId -> reason, first reason wins
  const add = (id, reason) => { if (!reasons.has(id)) reasons.set(id, reason); };
  for (const id of await sosRepository.currentCaregiverIds(elderlyId)) add(id, 'your caregiver');
  for (const id of await familyRepository.approvedFamilyIds(elderlyId)) add(id, 'family');
  if (latitude != null && longitude != null) {
    for (const c of await sosRepository.availableCaregiversWithLocation()) {
      if (haversineKm(latitude, longitude, Number(c.latitude), Number(c.longitude)) <= RADIUS_KM) add(c.user_id, 'caregiver nearby');
    }
  }
  return reasons;
}

async function describeRecipients(alertId, reasons = null) {
  const ids = reasons ? [...reasons.keys()] : await notificationRepository.recipientsOf('sos', alertId);
  const people = [];
  for (const id of ids) {
    const u = await userRepository.findById(id);
    if (u) people.push({ userId: u.user_id, name: u.name, role: u.user_type, reason: reasons?.get(id) ?? null });
  }
  return people;
}

function toPublicAlert(a, viewer) {
  const isOwner = viewer.user_id === a.elderly_id;
  return {
    alertId: a.alert_id,
    status: a.status,
    alertTime: a.alert_time,
    latitude: a.latitude === null ? null : Number(a.latitude),
    longitude: a.longitude === null ? null : Number(a.longitude),
    address: a.address ?? a.elderly_address,
    resolvedAt: a.resolved_at,
    resolvedBy: a.resolver_name ?? null,
    cancelledAt: a.cancelled_at,
    elderly: {
      userId: a.elderly_id,
      name: a.elderly_name,
      // Helpers need these at once; the elderly user already knows them.
      phoneNumber: isOwner ? null : a.elderly_phone,
      medicalNotes: isOwner ? null : a.medical_notes,
      emergencyContactName: a.emergency_contact_name,
      emergencyContactPhone: a.emergency_contact_phone,
    },
  };
}

/**
 * CR-36: before the elderly user holds the SOS button, show who would be told and where.
 * Same rules as raise(): GPS position if the phone has one, otherwise the saved home location.
 */
async function preview(elderly, { latitude, longitude }) {
  const lat = latitude ?? (elderly.latitude === null ? null : Number(elderly.latitude));
  const lng = longitude ?? (elderly.longitude === null ? null : Number(elderly.longitude));
  const reasons = await findRecipients(elderly.user_id, lat, lng);
  return { address: elderly.address ?? null, recipients: await describeRecipients(null, reasons) };
}

/** UC003: the elderly user confirms SOS. Pressing again while an alert is active returns the same alert. */
async function raise(elderly, { latitude, longitude, address }) {
  const existing = await sosRepository.findActiveForElderly(elderly.user_id);
  if (existing) {
    const recipients = await describeRecipients(existing.alert_id);
    return { alert: toPublicAlert(existing, elderly), recipients, alreadyActive: true, message: recipients.length ? 'Your alert is already active. Help has been told.' : NOBODY_MESSAGE };
  }
  const lat = latitude ?? (elderly.latitude === null ? null : Number(elderly.latitude));
  const lng = longitude ?? (elderly.longitude === null ? null : Number(elderly.longitude));
  const alertId = await sosRepository.create({ elderlyId: elderly.user_id, latitude: lat, longitude: lng, address: address ?? elderly.address });
  const reasons = await findRecipients(elderly.user_id, lat, lng);
  const where = address ?? elderly.address;
  for (const userId of reasons.keys()) {
    await notifier.send(userId, {
      type: 'sos',
      title: `Emergency: ${elderly.name} needs help`,
      message: `${elderly.name} pressed the SOS button${where ? ` at ${where}` : ''}. Please call or go now.`,
      relatedId: alertId,
    });
  }
  const recipients = await describeRecipients(alertId, reasons);
  return {
    alert: toPublicAlert(await sosRepository.findById(alertId), elderly),
    recipients,
    alreadyActive: false,
    message: recipients.length ? `Help is on the way. We told ${recipients.length} ${recipients.length === 1 ? 'person' : 'people'}.` : NOBODY_MESSAGE,
  };
}

async function loadVisible(user, alertId) {
  const a = await sosRepository.findById(alertId);
  if (!a) throw errors.notFound('Alert not found');
  if (a.elderly_id === user.user_id) return a;
  const recipients = await notificationRepository.recipientsOf('sos', alertId);
  if (!recipients.includes(user.user_id)) throw errors.notFound('Alert not found');
  return a;
}

/** UC003 AF2: the elderly user cancels (false alarm); everybody told is informed. */
async function cancel(elderly, alertId) {
  const a = await sosRepository.findById(alertId);
  if (!a || a.elderly_id !== elderly.user_id) throw errors.notFound('Alert not found');
  if (!(await sosRepository.close(alertId, 'cancelled'))) throw errors.conflict('INVALID_STATE', 'This alert is already closed');
  await notifier.sendMany(await notificationRepository.recipientsOf('sos', alertId), {
    type: 'sos_update', title: 'Alert cancelled', message: `${a.elderly_name} cancelled the emergency alert and is safe.`, relatedId: alertId,
  });
  return toPublicAlert(await sosRepository.findById(alertId), elderly);
}

/** A helper who was told (caregiver or family) marks the emergency as handled. */
async function resolve(helper, alertId) {
  const a = await loadVisible(helper, alertId);
  if (a.elderly_id === helper.user_id) throw errors.forbidden('Only a helper can mark the alert as resolved; you can cancel it');
  if (!(await sosRepository.close(alertId, 'resolved', helper.user_id))) throw errors.conflict('INVALID_STATE', 'This alert is already closed');
  const others = (await notificationRepository.recipientsOf('sos', alertId)).filter((id) => id !== helper.user_id);
  await notifier.sendMany([a.elderly_id, ...others], {
    type: 'sos_update', title: 'Emergency handled', message: `${helper.name} marked ${a.elderly_name}'s emergency as handled.`, relatedId: alertId,
  });
  return toPublicAlert(await sosRepository.findById(alertId), helper);
}

async function get(user, alertId) {
  const a = await loadVisible(user, alertId);
  return { alert: toPublicAlert(a, user), recipients: await describeRecipients(alertId) };
}

/** Elderly: own active alert (or null). Caregiver / family: active alerts they were told about. */
async function active(user) {
  if (user.user_type === 'elderly') {
    const a = await sosRepository.findActiveForElderly(user.user_id);
    return { alerts: a ? [toPublicAlert(a, user)] : [] };
  }
  return { alerts: (await sosRepository.listActiveForRecipient(user.user_id)).map((a) => toPublicAlert(a, user)) };
}

module.exports = { preview, raise, cancel, resolve, get, active, findRecipients, NOBODY_MESSAGE };
