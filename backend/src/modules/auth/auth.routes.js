// Routes: /api/auth
const express = require('express');
const rateLimit = require('express-rate-limit');
const env = require('../../config/env');
const { validate } = require('../../middleware/validate');
const { authenticate } = require('../../middleware/auth');
const { toPublicUser } = require('../../utils/userMapper');
const { registerSchema, loginSchema } = require('./auth.schemas');
const authService = require('./auth.service');

const router = express.Router();

// Brute-force protection on login (disabled in automated tests).
const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: env.loginRateLimit,
  standardHeaders: 'draft-7',
  legacyHeaders: false,
  skip: () => env.nodeEnv === 'test',
  message: { error: { code: 'TOO_MANY_ATTEMPTS', message: 'Too many login attempts. Please wait 15 minutes and try again.' } },
});

// UC001 Register
router.post('/register', validate(registerSchema), async (req, res) => {
  const user = await authService.register(req.body);
  res.status(201).json({ message: 'Account created successfully. Please log in.', user });
});

// UC002 Login
router.post('/login', loginLimiter, validate(loginSchema), async (req, res) => {
  const result = await authService.login(req.body);
  res.json(result);
});

// Current user (used by the app on start-up to restore the session)
router.get('/me', authenticate, (req, res) => {
  res.json({ user: toPublicUser(req.user) });
});

module.exports = router;
