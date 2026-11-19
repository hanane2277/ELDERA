// An error that carries an HTTP status and a stable machine-readable code.
// The Android app shows `message` to the user and may branch on `code`.
class HttpError extends Error {
  constructor(status, code, message, details) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

const errors = {
  badRequest: (message, details) => new HttpError(400, 'VALIDATION_ERROR', message, details),
  unauthorized: (message = 'Please log in again') => new HttpError(401, 'UNAUTHORIZED', message),
  invalidCredentials: () => new HttpError(401, 'INVALID_CREDENTIALS', 'Incorrect login details or password'),
  forbidden: (message = 'You do not have permission to do this') => new HttpError(403, 'FORBIDDEN', message),
  deactivated: () => new HttpError(403, 'ACCOUNT_DEACTIVATED', 'Your account has been deactivated. Please contact the administrator.'),
  notFound: (message = 'Not found') => new HttpError(404, 'NOT_FOUND', message),
  conflict: (code, message, details) => new HttpError(409, code, message, details),
};

module.exports = { HttpError, errors };
