// Development only: adds 6 approved, available demo caregivers (and, since Sprint 3, a demo family member) around Sulaymaniyah city centre so the
// recommendation (UC007) has realistic data to rank during manual testing and screenshots.
// Safe to run more than once (existing demo accounts are updated, not duplicated).
//   cd backend  ->  node scripts/seed-demo-caregivers.js
const bcrypt = require('bcryptjs');
const env = require('../src/config/env');
const pool = require('../src/db/pool');

const CENTRE = { lat: 35.5617, lng: 45.4329 }; // Sulaymaniyah city centre
const PASSWORD = 'Care1234';                    // demo password for all demo caregivers

// name, username, phone, km north, km east, rating (null = no ratings yet), ratings count, years, specialization
const DEMO = [
  ['Shilan Rauf', 'demo.shilan', '07501000001', 0.6, 0.3, 4.9, 23, 12, 'Dementia care'],
  ['Dara Omer', 'demo.dara', '07501000002', 1.8, -1.0, 4.4, 15, 6, 'Physiotherapy assistant'],
  ['Nasreen Kareem', 'demo.nasreen', '07501000003', -2.5, 2.0, 4.7, 31, 18, 'Registered nurse'],
  ['Hawre Salih', 'demo.hawre', '07501000004', 4.0, 3.5, 3.9, 8, 3, 'Companion and driver'],
  ['Bahar Ahmed', 'demo.bahar', '07501000005', -6.5, -4.0, null, 0, 1, 'Home help'],
  ['Kosrat Aziz', 'demo.kosrat', '07501000006', 8.5, 1.5, 4.2, 11, 9, 'Medication support'],
];

const kmToLat = (km) => km / 111.195;
const kmToLng = (km) => km / (111.195 * Math.cos((CENTRE.lat * Math.PI) / 180));

async function main() {
  const hash = await bcrypt.hash(PASSWORD, env.bcryptCost);
  for (const [name, username, phone, north, east, rating, count, years, spec] of DEMO) {
    const lat = CENTRE.lat + kmToLat(north);
    const lng = CENTRE.lng + kmToLng(east);
    const email = `${username.replace('demo.', '')}@demo.eldera`;
    await pool.query(
      `INSERT INTO users (name, username, email, password_hash, phone_number, user_type, address, latitude, longitude,
                          experience_years, specialization, is_available, approval_status, rating_avg, rating_count)
       VALUES (?, ?, ?, ?, ?, 'caregiver', 'Sulaymaniyah', ?, ?, ?, ?, 1, 'approved', ?, ?)
       ON DUPLICATE KEY UPDATE latitude = VALUES(latitude), longitude = VALUES(longitude), is_available = 1,
         approval_status = 'approved', is_active = 1, rating_avg = VALUES(rating_avg), rating_count = VALUES(rating_count),
         experience_years = VALUES(experience_years), specialization = VALUES(specialization)`,
      [name, username, email, hash, phone, lat, lng, years, spec, rating, count],
    );
    console.log(`${name.padEnd(16)} ${username.padEnd(14)} ${Math.hypot(north, east).toFixed(1)} km, rating ${rating ?? '-'}, ${years} yrs`);
  }
  console.log(`\nDemo caregivers ready (password: ${PASSWORD}). Requests near ${CENTRE.lat}, ${CENTRE.lng} will find them.`);

  // Sprint 3: a demo family member (daughter) with an APPROVED link to the elderly test user, so SOS,
  // missed-medicine alerts and family chat can be tested before family linking (UC018 / UC024, Sprint 4) exists.
  const [[elderly]] = await pool.query("SELECT user_id, name FROM users WHERE username = 'zahra.a'");
  if (elderly) {
    await pool.query(
      `INSERT INTO users (name, username, email, password_hash, phone_number, user_type, address)
       VALUES ('Sara Ahmed', 'demo.sara', 'sara@demo.eldera', ?, '07501000010', 'family', 'Sulaymaniyah')
       ON DUPLICATE KEY UPDATE is_active = 1`, [hash],
    );
    const [[family]] = await pool.query("SELECT user_id FROM users WHERE username = 'demo.sara'");
    await pool.query(
      `INSERT INTO family_link (family_id, elderly_id, relationship, status, responded_at)
       VALUES (?, ?, 'Daughter', 'approved', UTC_TIMESTAMP())
       ON DUPLICATE KEY UPDATE status = 'approved'`, [family.user_id, elderly.user_id],
    );
    console.log(`Demo family member: Sara Ahmed (demo.sara, password ${PASSWORD}), daughter of ${elderly.name}, link approved.`);
  }
  await pool.end();
}

main().catch((e) => { console.error(e.message); process.exit(1); });
