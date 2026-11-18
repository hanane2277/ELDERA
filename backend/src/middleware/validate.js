// Validates req.body / req.query / req.params with a zod schema.
// On success the parsed (trimmed, converted) values replace the originals.
const { errors } = require('../utils/httpError');

function validate(schema, source = 'body') {
  return (req, res, next) => {
    const result = schema.safeParse(req[source] ?? {});
    if (!result.success) {
      const details = result.error.issues.map((i) => ({
        field: i.path.join('.') || source,
        message: i.message,
      }));
      throw errors.badRequest(details[0].message, details);
    }
    if (source === 'query') {
      req.validatedQuery = result.data; // req.query is read-only in Express 5
    } else {
      req[source] = result.data;
    }
    next();
  };
}

module.exports = { validate };
