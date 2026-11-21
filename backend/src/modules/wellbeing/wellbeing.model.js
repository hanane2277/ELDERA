// CR-39 Wellbeing insight: an explainable risk score (0-100) for an elderly user.
//
// The app already collects signals every day. This model looks at them together, the way a careful relative would,
// and tells the family when the pattern is worrying. Every point of the score can be traced back to one factor,
// so the family (and the examiner) can see *why* the app is worried.
//
//   factor      weight  value 0..1
//   mood          30    "Not well" days (+ 0.3 for each "Okay" day) in the last 3 days, out of 3
//   medicines     25    share of the last 3 days' doses that were missed
//   sos           15    SOS alerts in the last 7 days that were not cancelled, out of 2
//   activity      15    hours since the app was last used: < 24 h = 0, 24-48 h = 0.5, more = 1
//   vitals        15    share of blood pressure / sugar readings in the last 3 days that were out of range
//
//   score = sum(weight x value), rounded.  low < 30 <= medium < 60 <= high
const WEIGHTS = { mood: 30, medicines: 25, sos: 15, activity: 15, vitals: 15 };
const LEVELS = { medium: 30, high: 60 };
const WINDOW_DAYS = 3;
const SOS_DAYS = 7;

const clamp01 = (x) => Math.max(0, Math.min(1, x));
const times = (n) => (n === 1 ? 'once' : n === 2 ? 'twice' : `${n} times`);
const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

/**
 * @param {object} s signals: { notWellDays, okayDays, missedDoses, dueDoses, sosCount, hoursInactive,
 *                               abnormalReadings, readings }
 * @returns {{score:number, level:'low'|'medium'|'high', factors:object[], reasons:string[]}}
 */
function assessSignals(s) {
  const value = {
    mood: clamp01(((s.notWellDays || 0) + 0.3 * (s.okayDays || 0)) / WINDOW_DAYS),
    medicines: s.dueDoses > 0 ? clamp01((s.missedDoses || 0) / s.dueDoses) : 0,
    sos: clamp01((s.sosCount || 0) / 2),
    activity: s.hoursInactive == null || s.hoursInactive < 24 ? 0 : s.hoursInactive < 48 ? 0.5 : 1,
    vitals: s.readings > 0 ? clamp01((s.abnormalReadings || 0) / s.readings) : 0,
  };
  const factors = Object.keys(WEIGHTS).map((key) => ({
    key, weight: WEIGHTS[key], value: Number(value[key].toFixed(2)), points: Math.round(WEIGHTS[key] * value[key]),
  }));
  const score = Math.round(Object.keys(WEIGHTS).reduce((sum, k) => sum + WEIGHTS[k] * value[k], 0));
  const level = score >= LEVELS.high ? 'high' : score >= LEVELS.medium ? 'medium' : 'low';

  // Plain sentences for the family, most important first.
  const reasons = [];
  if (s.notWellDays > 0) reasons.push(`Said "Not well" on ${s.notWellDays} of the last ${WINDOW_DAYS} days`);
  else if (s.okayDays > 0 && value.mood > 0) reasons.push(`Felt only "okay" on ${s.okayDays} of the last ${WINDOW_DAYS} days`);
  if (s.missedDoses > 0) reasons.push(`Missed ${s.missedDoses} of ${plural(s.dueDoses, 'medicine dose')} in the last ${WINDOW_DAYS} days`);
  if (s.sosCount > 0) reasons.push(`Pressed SOS ${times(s.sosCount)} this week`);
  if (value.activity > 0) {
    const days = Math.floor(s.hoursInactive / 24);
    reasons.push(`Has not used the app for ${plural(days, 'day')}`);
  }
  if (s.abnormalReadings > 0) {
    reasons.push(`${s.abnormalReadings} of ${plural(s.readings, 'health reading')} out of the normal range`);
  }
  // Keep the order of the biggest contributions first.
  const order = { mood: 0, medicines: 1, sos: 2, activity: 3, vitals: 4 };
  const keyOf = (r) => (r.startsWith('Said') || r.startsWith('Felt') ? 'mood' : r.startsWith('Missed') ? 'medicines'
    : r.startsWith('Pressed') ? 'sos' : r.startsWith('Has not') ? 'activity' : 'vitals');
  const pts = Object.fromEntries(factors.map((f) => [f.key, f.points]));
  reasons.sort((a, b) => (pts[keyOf(b)] - pts[keyOf(a)]) || (order[keyOf(a)] - order[keyOf(b)]));

  return { score, level, factors, reasons };
}

module.exports = { assessSignals, WEIGHTS, LEVELS, WINDOW_DAYS, SOS_DAYS };
