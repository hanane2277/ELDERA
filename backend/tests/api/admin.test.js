// API tests: UC010 Manage Users, UC019 Approve Caregivers, RBAC.
const { app, pool, request, resetDb, register, registerAndLogin, login, adminToken, auth } = require('../helpers/testUtils');

let admin;
beforeAll(async () => {
  await resetDb();
  admin = await adminToken();
});
afterAll(() => pool.end());

describe('RBAC — admin endpoints are admin-only', () => {
  test.each(['elderly', 'caregiver', 'family'])('%s gets 403 on /api/admin/users', async (role) => {
    const { token } = await registerAndLogin(role);
    const res = await request(app).get('/api/admin/users').set(auth(token));
    expect(res.status).toBe(403);
    expect(res.body.error.code).toBe('FORBIDDEN');
  });

  test('no token -> 401', async () => {
    const res = await request(app).get('/api/admin/users');
    expect(res.status).toBe(401);
  });
});

describe('UC010 Manage Users', () => {
  test('TC019_01 admin lists users with pagination', async () => {
    await register('elderly'); await register('family');
    const res = await request(app).get('/api/admin/users?page=1&pageSize=2').set(auth(admin));
    expect(res.status).toBe(200);
    expect(res.body.users).toHaveLength(2);
    expect(res.body.pagination).toMatchObject({ page: 1, pageSize: 2 });
    expect(res.body.pagination.total).toBeGreaterThanOrEqual(3);
  });

  test('filter by role and search by name/email', async () => {
    const target = await register('family', { name: 'Unique Searchname' });
    const byRole = await request(app).get('/api/admin/users?userType=family').set(auth(admin));
    expect(byRole.body.users.every((u) => u.userType === 'family')).toBe(true);
    const bySearch = await request(app).get('/api/admin/users?search=Searchname').set(auth(admin));
    expect(bySearch.body.users.map((u) => u.userId)).toEqual([target.userId]);
  });

  test('invalid filter -> 400', async () => {
    const res = await request(app).get('/api/admin/users?userType=doctor').set(auth(admin));
    expect(res.status).toBe(400);
  });

  test('view user details; unknown id -> 404; non-numeric id -> 400', async () => {
    const user = await register('elderly');
    expect((await request(app).get(`/api/admin/users/${user.userId}`).set(auth(admin))).body.user.email).toBe(user.email);
    expect((await request(app).get('/api/admin/users/999999').set(auth(admin))).status).toBe(404);
    expect((await request(app).get('/api/admin/users/abc').set(auth(admin))).status).toBe(400);
  });

  test('admin edits a user, including e-mail correction', async () => {
    const user = await register('elderly');
    const res = await request(app).put(`/api/admin/users/${user.userId}`).set(auth(admin))
      .send({ name: 'Corrected Name', email: 'Corrected@Test.local', medicalNotes: 'Asthma' });
    expect(res.status).toBe(200);
    expect(res.body.user).toMatchObject({ name: 'Corrected Name', email: 'corrected@test.local', medicalNotes: 'Asthma' });
  });

  test('admin edit: e-mail already used -> 409; field of wrong role -> 400', async () => {
    const a = await register('elderly');
    const b = await register('family');
    expect((await request(app).put(`/api/admin/users/${b.userId}`).set(auth(admin)).send({ email: a.email })).status).toBe(409);
    expect((await request(app).put(`/api/admin/users/${b.userId}`).set(auth(admin)).send({ medicalNotes: 'x' })).status).toBe(400);
  });

  test('administrator accounts cannot be edited or deactivated here', async () => {
    const [[row]] = await pool.query("SELECT user_id FROM users WHERE user_type = 'admin'");
    expect((await request(app).put(`/api/admin/users/${row.user_id}`).set(auth(admin)).send({ name: 'X Y' })).status).toBe(403);
    expect((await request(app).patch(`/api/admin/users/${row.user_id}/deactivate`).set(auth(admin))).status).toBe(403);
  });

  test('TC019_02 deactivate locks the user out immediately; activate restores access', async () => {
    const { user, token } = await registerAndLogin('family');
    const off = await request(app).patch(`/api/admin/users/${user.userId}/deactivate`).set(auth(admin));
    expect(off.status).toBe(200);
    expect(off.body.user.isActive).toBe(false);
    expect((await request(app).get('/api/users/me').set(auth(token))).status).toBe(403);
    await expect(login(user.email, user.password)).rejects.toThrow(/403/);

    const on = await request(app).patch(`/api/admin/users/${user.userId}/activate`).set(auth(admin));
    expect(on.body.user.isActive).toBe(true);
    await expect(login(user.email, user.password)).resolves.toEqual(expect.any(String));
  });

  test('deactivated account is kept in the database (soft delete)', async () => {
    const user = await register('elderly');
    await request(app).patch(`/api/admin/users/${user.userId}/deactivate`).set(auth(admin));
    const [[row]] = await pool.query('SELECT is_active FROM users WHERE user_id = ?', [user.userId]);
    expect(row.is_active).toBe(0);
  });
});

describe('UC019 Approve Caregivers', () => {
  test('pending caregivers are listed', async () => {
    const cg = await register('caregiver');
    const res = await request(app).get('/api/admin/caregivers/pending').set(auth(admin));
    expect(res.status).toBe(200);
    expect(res.body.caregivers.map((c) => c.userId)).toContain(cg.userId);
    expect(res.body.caregivers.every((c) => c.approvalStatus === 'pending')).toBe(true);
  });

  test('TC017_01 approve -> status approved, removed from pending list, caregiver notified', async () => {
    const { user, token } = await registerAndLogin('caregiver');
    const res = await request(app).patch(`/api/admin/caregivers/${user.userId}/approval`).set(auth(admin)).send({ decision: 'approved' });
    expect(res.status).toBe(200);
    expect(res.body.caregiver.approvalStatus).toBe('approved');

    const pending = await request(app).get('/api/admin/caregivers/pending').set(auth(admin));
    expect(pending.body.caregivers.map((c) => c.userId)).not.toContain(user.userId);

    const notes = await request(app).get('/api/users/me/notifications').set(auth(token));
    expect(notes.body.notifications[0]).toMatchObject({ type: 'approval', title: 'Account approved', isRead: false });
  });

  test('TC017_02 reject with reason -> status rejected, reason in notification', async () => {
    const { user, token } = await registerAndLogin('caregiver');
    const res = await request(app).patch(`/api/admin/caregivers/${user.userId}/approval`).set(auth(admin))
      .send({ decision: 'rejected', reason: 'Missing certificate' });
    expect(res.status).toBe(200);
    expect(res.body.caregiver.approvalStatus).toBe('rejected');
    const notes = await request(app).get('/api/users/me/notifications').set(auth(token));
    expect(notes.body.notifications[0].message).toMatch(/Missing certificate/);
  });

  test('same decision twice -> 409 ALREADY_DECIDED', async () => {
    const user = await register('caregiver');
    await request(app).patch(`/api/admin/caregivers/${user.userId}/approval`).set(auth(admin)).send({ decision: 'approved' });
    const res = await request(app).patch(`/api/admin/caregivers/${user.userId}/approval`).set(auth(admin)).send({ decision: 'approved' });
    expect(res.status).toBe(409);
  });

  test('approving a non-caregiver -> 400; invalid decision -> 400; unknown id -> 404', async () => {
    const elderly = await register('elderly');
    expect((await request(app).patch(`/api/admin/caregivers/${elderly.userId}/approval`).set(auth(admin)).send({ decision: 'approved' })).status).toBe(400);
    expect((await request(app).patch(`/api/admin/caregivers/${elderly.userId}/approval`).set(auth(admin)).send({ decision: 'maybe' })).status).toBe(400);
    expect((await request(app).patch('/api/admin/caregivers/999999/approval').set(auth(admin)).send({ decision: 'approved' })).status).toBe(404);
  });

  test('caregiver cannot approve itself (RBAC)', async () => {
    const { user, token } = await registerAndLogin('caregiver');
    const res = await request(app).patch(`/api/admin/caregivers/${user.userId}/approval`).set(auth(token)).send({ decision: 'approved' });
    expect(res.status).toBe(403);
  });
});
