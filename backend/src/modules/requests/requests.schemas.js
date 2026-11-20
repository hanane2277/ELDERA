// Request validation for Sprint 2 (UC005, UC006, UC009, UC013, UC021, UC022, caregiver availability).
const { z, text, trimmed, optionalText } = require('../common/fields');

const SERVICE_CATEGORIES = ['home_cleaning', 'medical_help', 'grocery_help', 'transportation'];
const MAX_DAYS_AHEAD = 60;

const lat = z.number({ error: 'Location is required' }).min(-90).max(90);
const lng = z.number({ error: 'Location is required' }).min(-180).max(180);

// The time must be at least 15 minutes from now (so a caregiver can still get there) and at most 60 days ahead.
const scheduledAt = text('Date and time')
  .refine((v) => !Number.isNaN(Date.parse(v)), 'Date and time is not valid')
  .transform((v) => new Date(v))
  .refine((d) => d.getTime() >= Date.now() + 15 * 60 * 1000, 'Please choose a time at least 15 minutes from now')
  .refine((d) => d.getTime() <= Date.now() + MAX_DAYS_AHEAD * 24 * 3600 * 1000, `Please choose a date within ${MAX_DAYS_AHEAD} days`);

const durationMinutes = z.number({ error: 'Duration is required' })
  .int('Duration must be a whole number of minutes')
  .min(15, 'Duration must be at least 15 minutes')
  .max(720, 'Duration must be at most 12 hours');

const common = {
  scheduledAt,
  durationMinutes,
  address: trimmed(3, 255, 'Address'),
  latitude: lat,
  longitude: lng,
  description: optionalText(1000, 'Description'),
};

// UC005 Request Service / UC006 Request Companionship share one endpoint.
const createRequestSchema = z.discriminatedUnion('requestType', [
  z.object({
    requestType: z.literal('service'),
    serviceCategory: z.enum(SERVICE_CATEGORIES, { error: 'Please choose a type of service' }),
    ...common,
  }),
  z.object({
    requestType: z.literal('companionship'),
    activity: trimmed(2, 100, 'Activity'),
    ...common,
  }),
], { error: 'Request type must be service or companionship' });

const requestIdParam = z.object({
  id: z.coerce.number({ error: 'Request id must be a number' }).int().positive('Request id must be a positive number'),
});

const selectCaregiverSchema = z.object({
  caregiverId: z.number({ error: 'Please choose a caregiver' }).int().positive(),
});

const ratingSchema = z.object({
  stars: z.number({ error: 'Please choose 1 to 5 stars' }).int().min(1, 'Please choose 1 to 5 stars').max(5, 'Please choose 1 to 5 stars'),
  comment: optionalText(500, 'Comment'),
});

const availabilitySchema = z.object({
  isAvailable: z.boolean({ error: 'isAvailable must be true or false' }),
  latitude: lat.optional(),
  longitude: lng.optional(),
}).refine((d) => (d.latitude === undefined) === (d.longitude === undefined), {
  message: 'Latitude and longitude must be provided together', path: ['longitude'],
});

module.exports = {
  SERVICE_CATEGORIES, createRequestSchema, requestIdParam, selectCaregiverSchema, ratingSchema, availabilitySchema,
};
