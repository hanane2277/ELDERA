// Acts as another demo user on the LOCAL server while a scene is recorded (e.g. Sara replies in the chat).
//   node act.js <username> <METHOD> <path> [json-body]
// The demo password is read from backend/scripts/seed-demo-caregivers.js; the admin password from the admin seed file.
const fs = require('fs');
const path = require('path');
const B = 'http://localhost:3000/api';
const root = path.join(__dirname, '..', '..');
const demo = fs.readFileSync(path.join(root, 'backend/scripts/seed-demo-caregivers.js'), 'utf8').match(/const PASSWORD = '([^']*)'/)[1];
const adm = fs.readFileSync(path.join(root, 'database/init/02_seed_admin.sql'), 'utf8').match(/--\s+password:\s*(\S+)/)[1];
(async () => {
  const [user, method, p, body] = process.argv.slice(2);
  const login = await fetch(`${B}/auth/login`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ identifier: user, password: user === 'admin' ? adm : demo }) }).then((r) => r.json());
  const r = await fetch(B + p, { method, headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${login.token}` },
    body: body || undefined });
  const t = await r.text();
  console.log(r.status, t.slice(0, 1500));
})();
