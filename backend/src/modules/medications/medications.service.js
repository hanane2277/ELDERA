// UC023 Manage Medication and UC004 Receive Medication Reminder (CR-07).
// Medicines can be managed by the elderly user, an approved linked family member, or a caregiver with an
// active (assigned / in progress) request for that elderly user. The reminders themselves ring on the phone
// (Android AlarmManager, works offline); the phone reports each dose here as "taken" or "missed".
const pool = require('../../db/pool');
const medicationRepository = require('../../repositories/medicationRepository');
const familyRepository = require('../../repositories/familyRepository');
const userRepository = require('../../repositories/userRepository');
const notifier = require('../../notifications/notifier');
const hub = require('../../realtime/hub');
const { errors } = require('../../utils/httpError');

async function hasActiveRequest(caregiverId, elderlyId) {
  const [rows] = await pool.query(
    "SELECT 1 FROM service_request WHERE caregiver_id = ? AND elderly_id = ? AND status IN ('assigned', 'in_progress') LIMIT 1",
    [caregiverId, elderlyId],
  );
  return rows.length > 0;
}

/** Throws unless this user may see and change the medicines of this elderly user. Returns the elderly user. */
async function assertAccess(user, elderlyId) {
  const elderly = await userRepository.findById(elderlyId);
  if (!elderly || elderly.user_type !== 'elderly' || !elderly.is_active) throw errors.notFound('Elderly user not found');
  if (user.user_type === 'elderly' && user.user_id === elderlyId) return elderly;
  if (user.user_type === 'family' && await familyRepository.isApprovedFamily(user.user_id, elderlyId)) return elderly;
  if (user.user_type === 'caregiver' && user.approval_status === 'approved' && await hasActiveRequest(user.user_id, elderlyId)) return elderly;
  throw errors.forbidden('You can only manage medicines of your own family member or of someone you are caring for now');
}

const toPublic = (m) => ({
  medicationId: m.medication_id,
  elderlyId: m.elderly_id,
  name: m.name,
  dosage: m.dosage,
  instructions: m.instructions,
  times: m.times.map((t) => ({ scheduleId: t.schedule_id, time: t.time })),
  addedBy: m.creator_name ?? null,
});

const describe = (m) => `${m.name} (${m.dosage}) at ${m.times.map((t) => t.time ?? t).join(', ')}`;

/** Tell the elderly user's phone(s) to reload the list and set the alarms again; tell them who changed it. */
async function changed(user, elderly, title, message, medicationId) {
  hub.emitToUser(elderly.user_id, 'medications:changed', { elderlyId: elderly.user_id });
  if (user.user_id !== elderly.user_id) {
    await notifier.send(elderly.user_id, { type: 'medication', title, message, relatedId: medicationId });
  }
}

async function list(user, elderlyId) {
  await assertAccess(user, elderlyId);
  return (await medicationRepository.listForElderly(elderlyId)).map(toPublic);
}

async function create(user, elderlyId, input) {
  const elderly = await assertAccess(user, elderlyId);
  const id = await medicationRepository.create({ ...input, elderlyId, createdBy: user.user_id });
  const med = await medicationRepository.findById(id);
  await changed(user, elderly, 'New medicine added', `${user.name} added ${describe(med)}. Your phone will remind you.`, id);
  return toPublic({ ...med, creator_name: user.name });
}

async function loadOwned(user, medicationId) {
  const med = await medicationRepository.findById(medicationId);
  if (!med || !med.is_active) throw errors.notFound('Medicine not found');
  const elderly = await assertAccess(user, med.elderly_id);
  return { med, elderly };
}

async function update(user, medicationId, input) {
  const { elderly } = await loadOwned(user, medicationId);
  await medicationRepository.update(medicationId, input);
  const med = await medicationRepository.findById(medicationId);
  await changed(user, elderly, 'Medicine changed', `${user.name} changed ${describe(med)}.`, medicationId);
  return toPublic(med);
}

async function remove(user, medicationId) {
  const { med, elderly } = await loadOwned(user, medicationId);
  await medicationRepository.deactivate(medicationId);
  await changed(user, elderly, 'Medicine removed', `${user.name} removed ${med.name} (${med.dosage}). You will not be reminded any more.`, medicationId);
}

/** UC004: the elderly user's phone reports a dose. A newly missed dose is reported to the family (UC004 EF1). */
async function logDose(elderly, { scheduleId, scheduledFor, status, reminderCount, snoozeCount }) {
  const schedule = await medicationRepository.findSchedule(scheduleId);
  if (!schedule || schedule.elderly_id !== elderly.user_id) throw errors.notFound('Medicine time not found');
  const before = await medicationRepository.findLog(scheduleId, scheduledFor);
  const log = await medicationRepository.saveLog({
    scheduleId, medicationId: schedule.medication_id, elderlyId: elderly.user_id, scheduledFor, status, reminderCount, snoozeCount,
  });
  if (status === 'missed' && !before) {
    await notifier.sendMany(await familyRepository.approvedFamilyIds(elderly.user_id), {
      type: 'medication_missed',
      title: 'Missed medicine',
      message: `${elderly.name} did not confirm taking ${schedule.name} (${schedule.dosage}) at ${schedule.time}.`,
      relatedId: schedule.medication_id,
    });
  }
  return {
    scheduleId: log.schedule_id, scheduledFor: log.scheduled_for, status: log.status,
    reminderCount: log.reminder_count, snoozeCount: log.snooze_count, acknowledgedAt: log.acknowledged_at,
  };
}

async function history(user, elderlyId, days) {
  await assertAccess(user, elderlyId);
  return (await medicationRepository.history(elderlyId, days)).map((l) => ({
    medicationId: l.medication_id, scheduleId: l.schedule_id, name: l.name, dosage: l.dosage, time: l.time,
    scheduledFor: l.scheduled_for, status: l.status, reminderCount: l.reminder_count, snoozeCount: l.snooze_count,
    acknowledgedAt: l.acknowledged_at,
  }));
}

module.exports = { list, create, update, remove, logDose, history, assertAccess };
