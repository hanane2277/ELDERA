// Reusable zod (v4) field validators shared by several modules.
const { z } = require('zod');

// Message for a missing value vs. a value of the wrong type.
const typeMessage = (label, typeName) => (issue) =>
  (issue.input === undefined ? `${label} is required` : `${label} must be ${typeName}`);

const text = (label) => z.string({ error: typeMessage(label, 'text') });

const trimmed = (min, max, label) =>
  text(label)
    .trim()
    .min(min, min === 1 ? `${label} is required` : `${label} must be at least ${min} characters`)
    .max(max, `${label} must be at most ${max} characters`);

const optionalText = (max, label) =>
  text(label).trim()
    .max(max, `${label} must be at most ${max} characters`)
    .transform((v) => (v === '' ? null : v))
    .nullable()
    .optional();

// Accepts "+964 770-123-4567" style input, stores digits with optional leading "+".
const phone = (label) =>
  text(label)
    .transform((v) => v.replace(/[\s\-()]/g, ''))
    .refine((v) => /^\+?[0-9]{7,15}$/.test(v), `${label} must contain 7 to 15 digits`);

const email = text('Email')
  .trim().toLowerCase()
  .max(100, 'Email must be at most 100 characters')
  .pipe(z.email('Email address is not valid'));

const number = (label) => z.number({ error: typeMessage(label, 'a number') });

const latitude = number('Latitude')
  .min(-90, 'Latitude must be between -90 and 90').max(90, 'Latitude must be between -90 and 90')
  .nullable().optional();

const longitude = number('Longitude')
  .min(-180, 'Longitude must be between -180 and 180').max(180, 'Longitude must be between -180 and 180')
  .nullable().optional();

const experienceYears = number('Experience')
  .int('Experience must be a whole number of years')
  .min(0, 'Experience cannot be negative').max(60, 'Experience must be at most 60 years')
  .optional();

// Both coordinates or neither.
const coordinatesTogether = (data, ctx) => {
  const hasLat = data.latitude !== undefined && data.latitude !== null;
  const hasLng = data.longitude !== undefined && data.longitude !== null;
  if (hasLat !== hasLng) {
    ctx.addIssue({ code: 'custom', path: ['longitude'], message: 'Latitude and longitude must be provided together' });
  }
};

// Shared optional profile fields (used by register, update profile, admin edit).
const profileFields = {
  address: optionalText(255, 'Address'),
  latitude,
  longitude,
  medicalNotes: optionalText(2000, 'Medical notes'),
  emergencyContactName: optionalText(100, 'Emergency contact name'),
  emergencyContactPhone: phone('Emergency contact phone').nullable().optional(),
  experienceYears,
  specialization: optionalText(100, 'Specialization'),
};

module.exports = { z, text, trimmed, optionalText, phone, email, latitude, longitude, coordinatesTogether, profileFields };
