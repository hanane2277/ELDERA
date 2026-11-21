// Express application (no network listening here, so tests can import it).
const express = require('express');
const helmet = require('helmet');
const morgan = require('morgan');
const env = require('./config/env');
const pool = require('./db/pool');
const { notFoundHandler, errorHandler } = require('./middleware/errorHandler');

const app = express();

app.disable('x-powered-by');
app.use(helmet());
app.use(express.json({ limit: '100kb' }));
if (env.nodeEnv === 'development') app.use(morgan('dev'));

// Health check: is the API up and can it reach MySQL?
app.get('/api/health', async (req, res) => {
  try {
    await pool.query('SELECT 1');
    res.json({ status: 'ok', database: 'connected', time: new Date().toISOString() });
  } catch {
    res.status(503).json({ status: 'error', database: 'unreachable' });
  }
});

app.use('/api/auth', require('./modules/auth/auth.routes'));
app.use('/api/users', require('./modules/users/users.routes'));
app.use('/api/admin', require('./modules/admin/admin.routes'));
const { requests, caregivers } = require('./modules/requests/requests.routes');
app.use('/api/requests', requests);
app.use('/api/caregivers', caregivers);
app.use('/api/sos', require('./modules/sos/sos.routes'));
app.use('/api/medications', require('./modules/medications/medications.routes'));
app.use('/api/vitals', require('./modules/health/health.routes')); // CR-41 (/api/health is the server check)
app.use('/api/chat', require('./modules/chat/chat.routes'));
const { links, family } = require('./modules/family/family.routes');
app.use('/api/links', links);
app.use('/api/family', family);
app.use('/api/moods', require('./modules/mood/mood.routes').router);

app.use(notFoundHandler);
app.use(errorHandler);

module.exports = app;
