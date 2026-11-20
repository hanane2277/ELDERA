// Rule-based AI caregiver recommendation (UC007, CR-04).
// Pure functions only (no database), so the algorithm can be unit-tested and shown in the thesis.
//
// 1. Filter (hard rules, done partly in SQL): approved, active, available caregivers with a known
//    location, not busy at the requested time, and at most RADIUS_KM away (Haversine distance).
// 2. Score 0-100 with the PSM 1 weights re-normalised after "availability" became a filter:
//      proximity 30/70 = 42.86 %, rating 25/70 = 35.71 %, experience 15/70 = 21.43 %.
// 3. Rank by score; ties go to the higher rating, then the shorter distance.
// 4. Keep the Top-5 (stored for automatic forwarding, CR-02).

const RADIUS_KM = 10;
const TOP_N = 5;
const WEIGHTS = { proximity: 30 / 70, rating: 25 / 70, experience: 15 / 70 };
const NEUTRAL_RATING = 3; // caregivers without ratings yet are treated as average (3 / 5)
const EXPERIENCE_CAP_YEARS = 20;

const toRad = (deg) => (deg * Math.PI) / 180;

/** Great-circle distance in km between two GPS points (Haversine formula). */
function haversineKm(lat1, lng1, lat2, lng2) {
  const R = 6371; // mean Earth radius, km
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
}

/** Each criterion normalised to 0..1. */
function criteria({ distanceKm, ratingAvg, experienceYears }) {
  return {
    proximity: Math.max(0, 1 - distanceKm / RADIUS_KM),
    rating: (ratingAvg ?? NEUTRAL_RATING) / 5,
    experience: Math.min(experienceYears ?? 0, EXPERIENCE_CAP_YEARS) / EXPERIENCE_CAP_YEARS,
  };
}

/** Weighted score 0..100 (whole number). */
function score(candidate) {
  const c = criteria(candidate);
  const total = WEIGHTS.proximity * c.proximity + WEIGHTS.rating * c.rating + WEIGHTS.experience * c.experience;
  return Math.round(100 * total);
}

/**
 * Ranks caregivers for a request location.
 * @param {{lat:number,lng:number}} origin  where the service takes place
 * @param {Array<{userId, latitude, longitude, ratingAvg, experienceYears}>} caregivers  already filtered by SQL
 * @returns Top-5 [{ ...caregiver, distanceKm, score, rank }]
 */
function rankCaregivers(origin, caregivers) {
  return caregivers
    .map((cg) => {
      const distanceKm = haversineKm(origin.lat, origin.lng, cg.latitude, cg.longitude);
      return { ...cg, distanceKm: Math.round(distanceKm * 100) / 100 };
    })
    .filter((cg) => cg.distanceKm <= RADIUS_KM)
    .map((cg) => ({ ...cg, score: score(cg) }))
    .sort((a, b) =>
      b.score - a.score
      || (b.ratingAvg ?? NEUTRAL_RATING) - (a.ratingAvg ?? NEUTRAL_RATING)
      || a.distanceKm - b.distanceKm)
    .slice(0, TOP_N)
    .map((cg, i) => ({ ...cg, rank: i + 1 }));
}

module.exports = { RADIUS_KM, TOP_N, WEIGHTS, haversineKm, criteria, score, rankCaregivers };
