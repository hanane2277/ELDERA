// Sends e-mails (CR-26). With BREVO_API_KEY (online server, CR-46) through Brevo's HTTPS API; with SMTP settings in
// .env through nodemailer.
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
  // CR-46: on the online server (Railway blocks SMTP on its trial plan) e-mail goes through Brevo's HTTPS API.
  if (process.env.BREVO_API_KEY) {
    const m = /^(.*)<(.+)>$/.exec(env.mail.from);
    const sender = m ? { name: m[1].trim(), email: m[2].trim() } : { name: 'ELDERA', email: env.mail.from };
    const res = await fetch('https://api.brevo.com/v3/smtp/email', {
      method: 'POST',
      headers: { 'api-key': process.env.BREVO_API_KEY, 'content-type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({ sender, to: [{ email: to }], subject, textContent: text }),
    });
    if (!res.ok) throw new Error(`E-mail could not be sent (Brevo ${res.status}): ${(await res.text()).slice(0, 200)}`);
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
