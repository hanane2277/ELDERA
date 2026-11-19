// Routes: /api/auth
const express = require('express');
const rateLimit = require('express-rate-limit');
const env = require('../../config/env');
const { validate } = require('../../middleware/validate');
const { authenticate } = require('../../middleware/auth');
const { toPublicUser } = require('../../utils/userMapper');
const { registerSchema, loginSchema, forgotPasswordSchema, resetPasswordSchema } = require('./auth.schemas');
const authService = require('./auth.service');

const router = express.Router();

// Brute-force protection (disabled in automated tests).
const limiter = (message) => rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: env.loginRateLimit,
  standardHeaders: 'draft-7',
  legacyHeaders: false,
  skip: () => env.nodeEnv === 'test',
  message: { error: { code: 'TOO_MANY_ATTEMPTS', message } },
});
const loginLimiter = limiter('Too many login attempts. Please wait 15 minutes and try again.');
const resetLimiter = limiter('Too many attempts. Please wait 15 minutes and try again.');

// UC001 Register
router.post('/register', validate(registerSchema), async (req, res) => {
  const user = await authService.register(req.body);
  res.status(201).json({ message: 'Account created successfully. Please log in.', user });
});

// UC002 Login (email, phone number or username, CR-25)
router.post('/login', loginLimiter, validate(loginSchema), async (req, res) => {
  const result = await authService.login(req.body);
  res.json(result);
});

// Forgot Password (CR-26): step 1 sends a code by e-mail, step 2 sets the new password.
router.post('/forgot-password', resetLimiter, validate(forgotPasswordSchema), async (req, res) => {
  res.json(await authService.forgotPassword(req.body));
});

router.post('/reset-password', resetLimiter, validate(resetPasswordSchema), async (req, res) => {
  res.json(await authService.resetPassword(req.body));
});

// Current user (used by the app on start-up to restore the session)
router.get('/me', authenticate, (req, res) => {
  res.json({ user: toPublicUser(req.user) });
});

module.exports = router;
