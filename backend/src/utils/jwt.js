// JSON Web Token creation and verification (HS256).
const jwt = require('jsonwebtoken');
const env = require('../config/env');

function signToken(user) {
  return jwt.sign(
    { sub: String(user.user_id), role: user.user_type },
    env.jwt.secret,
    { expiresIn: env.jwt.expiresIn, algorithm: 'HS256' },
  );
}

// Throws if the token is invalid or expired.
function verifyToken(token) {
  return jwt.verify(token, env.jwt.secret, { algorithms: ['HS256'] });
}

module.exports = { signToken, verifyToken };
