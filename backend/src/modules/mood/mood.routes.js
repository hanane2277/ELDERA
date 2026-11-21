// Routes: /api/moods  — daily "How do you feel today?" (CR-35).
// The elderly user taps Good / Okay / Not well once a day (they may change it the same day); approved family members
// are told, and "Not well" is marked so it stands out. The family dashboard shows today's answer (UC008).
const express = require('express');
const { z } = require('zod');
const pool = require('../../db/pool');
const { authenticate, authorize } = require('../../middleware/auth');
const { validate } = require('../../middleware/validate');
const familyRepository = require('../../repositories/familyRepository');
const notifier = require('../../notifications/notifier');

const MOODS = ['good', 'okay', 'not_well'];
const LABEL = { good: 'feels good today', okay: 'feels okay today', not_well: 'is not feeling well today' };

// The phone sends its own date, so "today" is the elderly user's day, not the server's.
const day = z.string({ error: 'date is required' }).regex(/^\d{4}-\d{2}-\d{2}$/, 'date must look like 2026-11-21');
const moodSchema = z.object({ mood: z.enum(MOODS, { error: 'Mood must be good, okay or not_well' }), date: day });

async function moodOn(elderlyId, date) {
  const [[row]] = await pool.query(
    "SELECT mood, DATE_FORMAT(checkin_date, '%Y-%m-%d') AS date, updated_at FROM mood_checkin WHERE elderly_id = ? AND checkin_date = ?",
    [elderlyId, date],
  );
  return row ? { mood: row.mood, date: row.date, at: row.updated_at } : null;
}

/** Latest answer of an elderly user (for the family dashboard). */
async function latestMood(elderlyId) {
  const [[row]] = await pool.query(
    "SELECT mood, DATE_FORMAT(checkin_date, '%Y-%m-%d') AS date, updated_at FROM mood_checkin WHERE elderly_id = ? ORDER BY checkin_date DESC LIMIT 1",
    [elderlyId],
  );
  return row ? { mood: row.mood, date: row.date, at: row.updated_at } : null;
}

const router = express.Router();
router.use(authenticate, authorize('elderly'));

router.get('/today', validate(z.object({ date: day }), 'query'), async (req, res) => {
  res.json({ checkin: await moodOn(req.user.user_id, req.validatedQuery.date) });
});

router.post('/', validate(moodSchema), async (req, res) => {
  const { mood, date } = req.body;
  const before = await moodOn(req.user.user_id, date);
  await pool.query(
    `INSERT INTO mood_checkin (elderly_id, checkin_date, mood) VALUES (?, ?, ?)
     ON DUPLICATE KEY UPDATE mood = VALUES(mood)`, [req.user.user_id, date, mood],
  );
  // Family is told when the answer is new or changed (tapping the same face twice sends nothing).
  if (before?.mood !== mood) {
    await notifier.sendMany(await familyRepository.approvedFamilyIds(req.user.user_id), {
      type: mood === 'not_well' ? 'mood_alert' : 'mood',
      title: mood === 'not_well' ? `${req.user.name} is not feeling well` : `How ${req.user.name} feels today`,
      message: `${req.user.name} ${LABEL[mood]}.${mood === 'not_well' ? ' You may want to call.' : ''}`,
      relatedId: req.user.user_id,
    });
  }
  // CR-39: a new answer may change the wellbeing picture; check it now rather than waiting for the job.
  await require('../wellbeing/wellbeing.service').checkOne(req.user.user_id);
  res.json({ message: 'Thank you. Your family can see how you feel today.', checkin: await moodOn(req.user.user_id, date) });
});

module.exports = { router, latestMood, MOODS };
