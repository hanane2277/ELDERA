// UC018 Link to Elderly User, UC024 Respond to Link Request (CR-08) and UC008 View Elderly Updates.
const familyRepository = require('../../repositories/familyRepository');
const userRepository = require('../../repositories/userRepository');
const monitoringRepository = require('../../repositories/monitoringRepository');
const sosRepository = require('../../repositories/sosRepository');
const notifier = require('../../notifications/notifier');
const { latestMood } = require('../mood/mood.routes');
const wellbeing = require('../wellbeing/wellbeing.service');
const { errors } = require('../../utils/httpError');

const UPDATE_DAYS = 14;
const CATEGORY = { home_cleaning: 'Home cleaning', medical_help: 'Medical help', grocery_help: 'Grocery help', transportation: 'Transportation' };
const STATUS = {
  pending: 'Choose a caregiver', recommended: 'Waiting for caregiver', assigned: 'Caregiver confirmed',
  in_progress: 'In progress', completed: 'Completed', cancelled: 'Cancelled',
};
const requestTitle = (r) => (r.request_type === 'companionship' ? `Companionship: ${r.activity}` : CATEGORY[r.service_category] || 'Service');

function toPublicLink(l, viewer) {
  const forFamily = viewer.user_type === 'family';
  return {
    linkId: l.link_id,
    status: l.status,
    relationship: l.relationship,
    requestedAt: l.requested_at,
    respondedAt: l.responded_at,
    // The other person of the link, as the viewer sees it.
    person: forFamily
      ? { userId: l.elderly_id, name: l.elderly_name, phoneNumber: l.status === 'approved' ? l.elderly_phone : null }
      : { userId: l.family_id, name: l.family_name, phoneNumber: l.status === 'approved' ? l.family_phone : null },
  };
}

// ------------------------------------------------------------------ UC018 family member

/** UC018: ask to follow an elderly user, found by email, phone number or username (CR-25). */
async function requestLink(family, { identifier, relationship }) {
  const elderly = await userRepository.findByIdentifier(identifier);
  // EF1: not found (also for a deactivated account or another role, so roles cannot be probed).
  if (!elderly || elderly.user_type !== 'elderly' || !elderly.is_active) {
    throw errors.notFound('No elderly user was found with that email, phone number or username');
  }
  const existing = await familyRepository.findPair(family.user_id, elderly.user_id);
  if (existing?.status === 'approved') throw errors.conflict('ALREADY_LINKED', `You are already linked to ${elderly.name}`); // AF1
  if (existing?.status === 'pending') throw errors.conflict('LINK_PENDING', `Your request is already waiting for ${elderly.name}'s answer`);
  const link = await familyRepository.request(family.user_id, elderly.user_id, relationship);
  await notifier.send(elderly.user_id, {
    type: 'link_request',
    title: 'Family link request',
    message: `${family.name} (${relationship}) would like to follow your care. Please accept or decline.`,
    relatedId: link.link_id,
  });
  return toPublicLink(link, family);
}

async function list(user) {
  const rows = user.user_type === 'family'
    ? await familyRepository.listForFamily(user.user_id)
    : await familyRepository.listForElderly(user.user_id);
  return rows.map((l) => toPublicLink(l, user));
}

// ------------------------------------------------------------------ UC024 elderly user

async function respond(elderly, linkId, decision) {
  const link = await familyRepository.findById(linkId);
  if (!link || link.elderly_id !== elderly.user_id) throw errors.notFound('Link request not found');
  if (!(await familyRepository.answer(linkId, decision))) throw errors.conflict('ALREADY_DECIDED', 'This request was already answered');
  const approved = decision === 'approved';
  await notifier.send(link.family_id, {
    type: 'link_update',
    title: approved ? 'Link accepted' : 'Link declined',
    message: approved
      ? `${elderly.name} accepted your request. You can now follow their care, get their alerts and chat with them.`
      : `${elderly.name} declined your request to follow their care.`,
    relatedId: link.elderly_id,
  });
  return toPublicLink(await familyRepository.findById(linkId), elderly);
}

/** Either side can end a link (or the family member can withdraw a waiting request). */
async function removeLink(user, linkId) {
  const link = await familyRepository.findById(linkId);
  const mine = link && (link.family_id === user.user_id || link.elderly_id === user.user_id);
  if (!mine) throw errors.notFound('Link not found');
  await familyRepository.remove(linkId);
  if (link.status === 'approved') {
    const other = user.user_id === link.family_id ? link.elderly_id : link.family_id;
    await notifier.send(other, {
      type: 'link_update', title: 'Link removed', message: `${user.name} removed the family link.`, relatedId: user.user_id,
    });
  }
}

// ------------------------------------------------------------------ UC008 family dashboard

async function assertFollowing(family, elderlyId) {
  if (!(await familyRepository.isApprovedFamily(family.user_id, elderlyId))) {
    throw errors.notFound('You are not linked to this elderly user');
  }
  return userRepository.findById(elderlyId);
}

/** Everything that happened recently, newest first (UC008 NF3): requests, SOS alerts, medicines. */
function buildUpdates(requests, alerts, doses) {
  const updates = [
    ...requests.map((r) => ({
      kind: 'request', id: r.request_id, title: requestTitle(r), status: r.status, statusLabel: STATUS[r.status],
      detail: r.caregiver_name ? `Caregiver: ${r.caregiver_name}` : STATUS[r.status], when: r.scheduled_at, at: r.changed_at,
    })),
    ...alerts.map((a) => ({
      kind: 'sos', id: a.alert_id, title: 'Emergency alert (SOS)', status: a.status,
      statusLabel: { active: 'Active', resolved: 'Handled', cancelled: 'Cancelled' }[a.status],
      detail: a.status === 'resolved' ? `Handled by ${a.resolver_name}` : (a.address || ''), when: a.alert_time, at: a.changed_at,
    })),
    ...doses.map((d) => ({
      kind: 'medication', id: d.medication_id, title: `${d.name} (${d.dosage})`, status: d.status,
      statusLabel: d.status === 'taken' ? 'Taken' : 'Missed', detail: `Dose of ${d.time}`, when: d.scheduled_for, at: d.changed_at,
    })),
  ];
  return updates.sort((a, b) => new Date(b.at) - new Date(a.at));
}

async function overview(family, elderlyId) {
  const elderly = await assertFollowing(family, elderlyId);
  const [requests, alerts, doses, dosesPerDay, next, active] = await Promise.all([
    monitoringRepository.recentRequests(elderlyId, UPDATE_DAYS),
    monitoringRepository.recentAlerts(elderlyId, UPDATE_DAYS),
    monitoringRepository.recentDoses(elderlyId, UPDATE_DAYS),
    monitoringRepository.dailyDoseCount(elderlyId),
    monitoringRepository.nextRequest(elderlyId),
    sosRepository.findActiveForElderly(elderlyId),
  ]);
  const startOfToday = new Date(); startOfToday.setHours(0, 0, 0, 0);
  const today = doses.filter((d) => new Date(d.scheduled_for) >= startOfToday);
  return {
    elderly: {
      userId: elderly.user_id, name: elderly.name, phoneNumber: elderly.phone_number, address: elderly.address,
      medicalNotes: elderly.medical_notes, relationship: await familyRepository.relationship(family.user_id, elderlyId),
    },
    activeSos: active ? { alertId: active.alert_id, alertTime: active.alert_time, address: active.address } : null,
    medicinesToday: {
      doses: dosesPerDay,
      taken: today.filter((d) => d.status === 'taken').length,
      missed: today.filter((d) => d.status === 'missed').length,
    },
    nextRequest: next ? {
      requestId: next.request_id, title: requestTitle(next), status: next.status, statusLabel: STATUS[next.status],
      scheduledAt: next.scheduled_at, caregiverName: next.caregiver_name,
    } : null,
    updates: buildUpdates(requests, alerts, doses),
    days: UPDATE_DAYS,
    // CR-35: the latest "How do you feel today?" answer (the phone decides whether it is today's).
    mood: await latestMood(elderlyId),
    // CR-39: the wellbeing score with its reasons (explainable risk model).
    wellbeing: await wellbeing.assess(elderlyId),
    // CR-41: latest blood pressure and blood sugar.
    health: await require('../health/health.service').latest(elderlyId),
  };
}

module.exports = { requestLink, list, respond, removeLink, overview, assertFollowing, buildUpdates };
