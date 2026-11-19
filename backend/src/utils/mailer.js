// Sends e-mails (CR-26). With SMTP settings in .env, real e-mails are sent through nodemailer.
// Without them (development), the e-mail is printed in the server console so the developer can
// read the code. In automated tests, e-mails are kept in `outbox` so tests can read them.
const nodemailer = require('nodemailer');
const env = require('../config/env');

const outbox = [];
let transporter = null;

async function sendMail({ to, subject, text }) {
  if (env.nodeEnv === 'test') {
    outbox.push({ to, subject, text });
    return;
  }
  if (!env.mail.smtp) {
    console.log(`\n----- [DEV E-MAIL, not sent] -----\nTo: ${to}\nSubject: ${subject}\n\n${text}\n----------------------------------\n`);
    return;
  }
  transporter ??= nodemailer.createTransport(env.mail.smtp);
  await transporter.sendMail({ from: env.mail.from, to, subject, text });
}

module.exports = { sendMail, outbox };
