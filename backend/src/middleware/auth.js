// Authentication (JWT) and Role-Based Access Control (RBAC) middleware.
const { verifyToken } = require('../utils/jwt');
const { errors } = require('../utils/httpError');
const userRepository = require('../repositories/userRepository');

// Verifies "Authorization: Bearer <token>" and loads the current user.
// The user is re-read from the database on every request so that a
// deactivated account is locked out immediately, even with a valid token.
async function authenticate(req, res, next) {
  const header = req.headers.authorization || '';
  const [scheme, token] = header.split(' ');
  if (scheme !== 'Bearer' || !token) throw errors.unauthorized('Missing access token');

  let payload;
  try {
    payload = verifyToken(token);
  } catch (e) {
    throw errors.unauthorized(e.name === 'TokenExpiredError' ? 'Session expired, please log in again' : 'Invalid access token');
  }

  const user = await userRepository.findById(Number(payload.sub));
  if (!user) throw errors.unauthorized('Account no longer exists');
  if (!user.is_active) throw errors.deactivated();

  req.user = user; // raw DB row
  await require('../modules/wellbeing/wellbeing.service').touch(user); // CR-39: last use of the app
  next();
}

// Allows the request only for the listed roles, e.g. authorize('admin').
function authorize(...roles) {
  return (req, res, next) => {
    if (!req.user || !roles.includes(req.user.user_type)) {
      throw errors.forbidden();
    }
    next();
  };
}

// For caregiver-only features that need admin approval first (used from Sprint 2).
function requireApprovedCaregiver(req, res, next) {
  if (req.user.user_type === 'caregiver' && req.user.approval_status !== 'approved') {
    throw errors.forbidden('Your caregiver account is waiting for administrator approval');
  }
  next();
}

module.exports = { authenticate, authorize, requireApprovedCaregiver };
