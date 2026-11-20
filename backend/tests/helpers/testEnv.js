// Runs before every test file (before any src module is loaded).
// Points the app at the separate test database and makes hashing fast.
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '..', '..', '.env') });

process.env.NODE_ENV = 'test';
process.env.DB_NAME = process.env.DB_TEST_NAME || 'eldera_test';
process.env.BCRYPT_COST = '4'; // fast hashing in tests only; production uses 12
process.env.JWT_SECRET = process.env.JWT_SECRET || 'test-secret-test-secret-test-secret-123';
process.env.FCM_SERVICE_ACCOUNT = ''; // never send real Firebase pushes from the automated tests
