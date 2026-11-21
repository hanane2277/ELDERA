// Business logic for Sprint 2: service / companionship requests, the rule-based recommendation,
// offers with automatic forwarding, cancelling, progress and rating.
// UC005, UC006, UC007, UC009, UC012, UC013, UC021, UC022 and CR-01 to CR-05.
const pool = require('../../db/pool');
const env = require('../../config/env');
const requestRepository = require('../../repositories/requestRepository');
const recommendationRepository = require('../../repositories/recommendationRepository');
const ratingRepository = require('../../repositories/ratingRepository');
const familyRepository = require('../../repositories/familyRepository');
const notifier = require('../../notifications/notifier');
const userRepository = require('../../repositories/userRepository');
const { rankCaregivers } = require('./recommendation');
const { errors, HttpError } = require('../../utils/httpError');
const { toPublicUser } = require('../../utils/userMapper');

const CANCELLABLE = ['pending', 'recommended', 'assigned']; // CR-03
const CATEGORY_LABELS = {
  home_cleaning: 'Home cleaning', medical_help: 'Medical help', grocery_help: 'Grocery help', transportation: 'Transportation',
};

const conflict = (message) => new HttpError(409, 'INVALID_STATE', message);
const endOf = (row) => new Date(new Date(row.scheduled_at).getTime() + row.duration_minutes * 60 * 1000);
const what = (row) => (row.request_type === 'companionship'
  ? `companionship (${row.activity})` : (CATEGORY_LABELS[row.service_category] || row.service_category).toLowerCase());

// ------------------------------------------------------------------ JSON shapes
function toPublicRequest(row, viewer) {
  if (!row) return null;
  const req = {
    requestId: row.request_id,
    requestType: row.request_type,
    serviceCategory: row.service_category,
    activity: row.activity,
    description: row.description,
    scheduledAt: row.scheduled_at,
    durationMinutes: row.duration_minutes,
    address: row.address,
    latitude: row.latitude,
    longitude: row.longitude,
    status: row.status,
    createdAt: row.created_at,
    startedAt: row.started_at,
    completedAt: row.completed_at,
    cancelledAt: row.cancelled_at,
    elderly: { userId: row.elderly_id, name: row.elderly_name },
    caregiver: row.caregiver_id ? {
      userId: row.caregiver_id,
      name: row.caregiver_name,
      ratingAvg: row.caregiver_rating_avg,
      ratingCount: row.caregiver_rating_count,
      experienceYears: row.caregiver_experience_years,
      specialization: row.caregiver_specialization,
    } : null,
    rating: row.rating_stars ? { stars: row.rating_stars, comment: row.rating_comment } : null,
  };
  // Phone numbers are shared only between the elderly user and the caregiver who accepted.
  const contactShared = ['assigned', 'in_progress', 'completed'].includes(row.status);
  if (contactShared && viewer?.user_type === 'caregiver') req.elderly.phoneNumber = row.elderly_phone;
  if (contactShared && viewer?.user_type === 'elderly' && req.caregiver) req.caregiver.phoneNumber = row.caregiver_phone;
  return req;
}

function toPublicRecommendation(r) {
  return {
    caregiverId: r.caregiver_id,
    name: r.name,
    rank: r.rank_position,
    score: Number(r.score),
    distanceKm: Number(r.distance_km),
    ratingAvg: r.rating_avg,
    ratingCount: r.rating_count,
    experienceYears: r.experience_years,
    specialization: r.specialization,
    offerStatus: r.offer_status,
  };
}

// ------------------------------------------------------------------ helpers
async function notify(userId, type, title, message, relatedId) {
  await notifier.send(userId, { type, title, message, relatedId });
}

async function notifyFamily(elderlyId, title, message, relatedId) {
  for (const familyId of await familyRepository.approvedFamilyIds(elderlyId)) {
    await notify(familyId, 'request_update', title, message, relatedId);
  }
}

async function loadOwned(user, requestId) {
  const row = await requestRepository.findById(requestId);
  if (!row || row.elderly_id !== user.user_id) throw errors.notFound('Request not found');
  return row;
}

/** UC007: calculate and store the Top-5 for a request. */
async function recommend(row) {
  const candidates = await requestRepository.findCandidateCaregivers(new Date(row.scheduled_at), endOf(row));
  const ranked = rankCaregivers(
    { lat: Number(row.latitude), lng: Number(row.longitude) },
    candidates.map((c) => ({
      userId: c.user_id, latitude: Number(c.latitude), longitude: Number(c.longitude),
      ratingAvg: c.rating_avg === null ? null : Number(c.rating_avg), experienceYears: c.experience_years,
    })),
  );
  await recommendationRepository.replaceForRequest(row.request_id, row.elderly_id, ranked);
  return (await recommendationRepository.listForRequest(row.request_id)).map(toPublicRecommendation);
}

const NO_CAREGIVER_MESSAGE = 'No caregivers are available near you at that time. Please try again later or choose another time.';

// ------------------------------------------------------------------ elderly user
/** UC005 / UC006: save the request, then run the recommendation (UC007). */
async function createRequest(user, input) {
  const requestId = await requestRepository.create({
    elderlyId: user.user_id,
    requestType: input.requestType,
    serviceCategory: input.serviceCategory,
    activity: input.activity,
    description: input.description,
    scheduledAt: input.scheduledAt,
    durationMinutes: input.durationMinutes,
    address: input.address,
    latitude: input.latitude,
    longitude: input.longitude,
  });
  const row = await requestRepository.findById(requestId);
  const recommendations = await recommend(row);
  return {
    request: toPublicRequest(row, user),
    recommendations,
    message: recommendations.length ? 'Here are the best caregivers for you' : NO_CAREGIVER_MESSAGE,
  };
}

async function getRecommendations(user, requestId) {
  await loadOwned(user, requestId);
  return (await recommendationRepository.listForRequest(requestId)).map(toPublicRecommendation);
}

/** "Search again" for a request that is still pending (UC007 AF1, or after everybody declined). */
async function refreshRecommendations(user, requestId) {
  const row = await loadOwned(user, requestId);
  if (row.status !== 'pending') throw conflict('This request already has a caregiver or was closed');
  const recommendations = await recommend(row);
  return { recommendations, message: recommendations.length ? 'Here are the best caregivers for you' : NO_CAREGIVER_MESSAGE };
}

/** UC005 steps 6-7: the elderly user picks one of the Top-5; the request is offered to that caregiver. */
async function selectCaregiver(user, requestId, caregiverId) {
  const row = await loadOwned(user, requestId);
  if (row.status !== 'pending') throw conflict('A caregiver has already been chosen for this request');
  const recs = await recommendationRepository.listForRequest(requestId);
  const rec = recs.find((r) => r.caregiver_id === caregiverId);
  if (!rec) throw errors.badRequest('Please choose one of the recommended caregivers');
  if (rec.offer_status !== 'waiting') throw conflict(`${rec.name} has already answered this request; please choose someone else`);
  if (!(await requestRepository.isCaregiverStillEligible(caregiverId, new Date(row.scheduled_at), endOf(row)))) {
    await recommendationRepository.setOfferStatus(requestId, caregiverId, 'expired');
    throw conflict(`${rec.name} is no longer available; please choose someone else`);
  }
  if (!(await requestRepository.transition(requestId, ['pending'], 'recommended'))) {
    throw conflict('This request has changed; please refresh');
  }
  await recommendationRepository.setOfferStatus(requestId, caregiverId, 'offered');
  await notify(caregiverId, 'assignment', 'New request', `${row.elderly_name} needs ${what(row)}. Please accept or decline.`, requestId);
  return toPublicRequest(await requestRepository.findById(requestId), user);
}

/** UC013 / CR-03: cancel while pending, recommended or assigned; tell the caregiver involved. */
async function cancelRequest(user, requestId) {
  const row = await loadOwned(user, requestId);
  if (!CANCELLABLE.includes(row.status)) {
    throw conflict('This request cannot be cancelled because the service has already started or ended');
  }
  const offered = (await recommendationRepository.listForRequest(requestId)).find((r) => r.offer_status === 'offered');
  if (!(await requestRepository.transition(requestId, CANCELLABLE, 'cancelled'))) throw conflict('This request has changed; please refresh');
  await recommendationRepository.expireOpen(requestId);
  const toTell = row.caregiver_id || offered?.caregiver_id;
  if (toTell) await notify(toTell, 'request_update', 'Request cancelled', `${row.elderly_name} cancelled the ${what(row)} request.`, requestId);
  return toPublicRequest(await requestRepository.findById(requestId), user);
}

/**
 * UC022: rate the caregiver of a completed request (once). CR-38: an approved family member may rate for their relative
 * (some elderly users cannot); whoever rates first, the request has one rating.
 */
async function rateCaregiver(user, requestId, { stars, comment }) {
  let row;
  if (user.user_type === 'family') {
    row = await requestRepository.findById(requestId);
    if (!row || !(await familyRepository.isApprovedFamily(user.user_id, row.elderly_id))) throw errors.notFound('Request not found');
  } else {
    row = await loadOwned(user, requestId);
  }
  if (row.status !== 'completed') throw conflict('You can rate the caregiver after the service is completed');
  if (row.rating_stars) throw new HttpError(409, 'ALREADY_RATED', 'This service has already been rated');
  await ratingRepository.create({ requestId, elderlyId: row.elderly_id, caregiverId: row.caregiver_id, stars, comment });
  await ratingRepository.refreshCaregiverAverage(row.caregiver_id);
  const who = user.user_type === 'family' ? `${user.name} (${row.elderly_name}'s family)` : row.elderly_name;
  await notify(row.caregiver_id, 'rating', 'New rating', `${who} rated your service ${stars} out of 5.`, requestId);
  return toPublicRequest(await requestRepository.findById(requestId), user);
}

// ------------------------------------------------------------------ caregiver
/** CR-02: offer the request to the next caregiver of the stored Top-5, or return it to pending. */
async function forward(row, previousName, reason) {
  const recs = await recommendationRepository.listForRequest(row.request_id);
  for (const next of recs.filter((r) => r.offer_status === 'waiting')) {
    if (await requestRepository.isCaregiverStillEligible(next.caregiver_id, new Date(row.scheduled_at), endOf(row))) {
      await recommendationRepository.setOfferStatus(row.request_id, next.caregiver_id, 'offered');
      await notify(next.caregiver_id, 'assignment', 'New request', `${row.elderly_name} needs ${what(row)}. Please accept or decline.`, row.request_id);
      await notify(row.elderly_id, 'request_update', 'Request forwarded',
        `${previousName} ${reason}, so we sent your request to ${next.name}.`, row.request_id);
      return;
    }
    await recommendationRepository.setOfferStatus(row.request_id, next.caregiver_id, 'expired');
  }
  await requestRepository.transition(row.request_id, ['recommended'], 'pending');
  await notify(row.elderly_id, 'request_update', 'No caregiver available',
    `${previousName} ${reason} and no other recommended caregiver is free. Please search again or try another time.`, row.request_id);
}

async function loadOffered(caregiver, requestId) {
  const row = await requestRepository.findById(requestId);
  const recs = row ? await recommendationRepository.listForRequest(requestId) : [];
  const mine = recs.find((r) => r.caregiver_id === caregiver.user_id && r.offer_status === 'offered');
  if (!row || !mine || row.status !== 'recommended') throw errors.notFound('This request is no longer waiting for your answer');
  return { row, mine };
}

/** Why and until when a request is offered to a caregiver (CR-02). */
function offerInfo(o) {
  return {
    distanceKm: Number(o.distance_km),
    score: Number(o.score),
    offeredAt: o.offered_at,
    respondBy: new Date(new Date(o.offered_at).getTime() + env.offerTimeoutMinutes * 60 * 1000),
  };
}

async function listOffers(caregiver) {
  const offers = await recommendationRepository.listOffersForCaregiver(caregiver.user_id);
  const result = [];
  for (const o of offers) {
    const row = await requestRepository.findById(o.request_id);
    result.push({
      ...toPublicRequest(row, caregiver),
      offer: offerInfo(o),
    });
  }
  return result;
}

/** UC009: accept -> assigned; the elderly user and linked family are told. */
async function acceptOffer(caregiver, requestId) {
  const { row } = await loadOffered(caregiver, requestId);
  if (!(await requestRepository.transition(requestId, ['recommended'], 'assigned', { setCaregiver: caregiver.user_id }))) {
    throw conflict('This request has changed; please refresh');
  }
  await recommendationRepository.setOfferStatus(requestId, caregiver.user_id, 'accepted');
  await notify(row.elderly_id, 'request_update', 'Caregiver confirmed', `${caregiver.name} accepted your ${what(row)} request.`, requestId);
  await notifyFamily(row.elderly_id, 'Caregiver confirmed', `${caregiver.name} will help ${row.elderly_name} (${what(row)}).`, requestId);
  return toPublicRequest(await requestRepository.findById(requestId), caregiver);
}

/** UC009 AF1 / CR-02: decline -> automatically forwarded to the next caregiver. */
async function declineOffer(caregiver, requestId) {
  const { row } = await loadOffered(caregiver, requestId);
  await recommendationRepository.setOfferStatus(requestId, caregiver.user_id, 'declined');
  await forward(row, caregiver.name, 'is not available');
  return { message: 'You declined the request' };
}

/** CR-02 timeout: offers without an answer after N minutes are forwarded (run every minute by server.js). */
async function expireStaleOffers() {
  const stale = await recommendationRepository.findStaleOffers(env.offerTimeoutMinutes);
  for (const s of stale) {
    const row = await requestRepository.findById(s.request_id);
    const cg = await userRepository.findById(s.caregiver_id);
    await recommendationRepository.setOfferStatus(s.request_id, s.caregiver_id, 'expired');
    await notify(s.caregiver_id, 'request_update', 'Request expired', `You did not answer in ${env.offerTimeoutMinutes} minutes, so the request was sent to another caregiver.`, s.request_id);
    await forward(row, cg.name, `did not answer within ${env.offerTimeoutMinutes} minutes`);
  }
  return stale.length;
}

/** UC021: Start Service (assigned -> in_progress) and Complete Service (in_progress -> completed). */
async function updateProgress(caregiver, requestId, action) {
  const [from, to, title, verb] = action === 'start'
    ? ['assigned', 'in_progress', 'Service started', 'has started']
    : ['in_progress', 'completed', 'Service completed', 'has completed'];
  const row = await requestRepository.findById(requestId);
  if (!row || row.caregiver_id !== caregiver.user_id) throw errors.notFound('Request not found');
  if (!(await requestRepository.transition(requestId, [from], to, { caregiverId: caregiver.user_id }))) {
    throw conflict(action === 'start' ? 'Only an accepted request can be started' : 'Only a started request can be completed');
  }
  const extra = action === 'complete' ? ' You can now rate the service.' : '';
  await notify(row.elderly_id, 'request_update', title, `${caregiver.name} ${verb} your ${what(row)} request.${extra}`, requestId);
  await notifyFamily(row.elderly_id, title, `${caregiver.name} ${verb} the ${what(row)} for ${row.elderly_name}.${extra}`, requestId);
  return toPublicRequest(await requestRepository.findById(requestId), caregiver);
}

/** Caregiver availability switch; turning it on needs a location (from the phone GPS). */
async function setAvailability(caregiver, { isAvailable, latitude, longitude }) {
  const fields = {};
  if (latitude !== undefined) Object.assign(fields, { latitude, longitude });
  const hasLocation = latitude !== undefined || caregiver.latitude !== null;
  if (isAvailable && !hasLocation) {
    throw errors.badRequest('Please turn on location so we can find requests near you', [{ field: 'latitude', message: 'Location is required' }]);
  }
  if (Object.keys(fields).length) await userRepository.update(caregiver.user_id, fields);
  await pool.query('UPDATE users SET is_available = ? WHERE user_id = ?', [isAvailable ? 1 : 0, caregiver.user_id]);
  return toPublicUser(await userRepository.findById(caregiver.user_id));
}

// ------------------------------------------------------------------ shared
/** UC012: the elderly user's requests, or the caregiver's accepted work. */
async function listMine(user) {
  const rows = user.user_type === 'caregiver'
    ? await requestRepository.listForCaregiver(user.user_id)
    : await requestRepository.listForElderly(user.user_id);
  return rows.map((r) => toPublicRequest(r, user));
}

async function getRequest(user, requestId) {
  const row = await requestRepository.findById(requestId);
  if (!row) throw errors.notFound('Request not found');
  const isOwner = row.elderly_id === user.user_id;
  const isAssigned = row.caregiver_id === user.user_id;
  let myOffer = null;
  if (user.user_type === 'caregiver' && !isAssigned) {
    const recs = await recommendationRepository.listForRequest(requestId);
    myOffer = recs.find((r) => r.caregiver_id === user.user_id && r.offer_status === 'offered') || null;
  }
  // UC008: an approved family member may read (not change) their relative's requests.
  const isFamily = user.user_type === 'family' && await familyRepository.isApprovedFamily(user.user_id, row.elderly_id);
  if (!isOwner && !isAssigned && !myOffer && !isFamily && user.user_type !== 'admin') throw errors.notFound('Request not found');
  const result = toPublicRequest(row, user);
  if (myOffer) result.offer = offerInfo(myOffer);
  if (isOwner) result.recommendations = (await recommendationRepository.listForRequest(requestId)).map(toPublicRecommendation);
  return result;
}

module.exports = {
  createRequest, getRecommendations, refreshRecommendations, selectCaregiver, cancelRequest, rateCaregiver,
  listOffers, acceptOffer, declineOffer, expireStaleOffers, updateProgress, setAvailability, listMine, getRequest,
  toPublicRequest,
};
