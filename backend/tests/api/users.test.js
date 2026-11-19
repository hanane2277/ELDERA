// API tests: UC014 Manage Profile (+ change password).
const { app, pool, request, resetDb, registerAndLogin, login, auth } = require('../helpers/testUtils');

beforeAll(resetDb);
afterAll(() => pool.end());

describe('UC014 Manage Profile', () => {
  test('GET /api/users/me returns own profile without password', async () => {
    const { user, token } = await registerAndLogin('elderly');
    const res = await request(app).get('/api/users/me').set(auth(token));
    expect(res.status).toBe(200);
    expect(res.body.user).toMatchObject({ userId: user.userId, emergencyContactName: 'John' });
    expect(JSON.stringify(res.body)).not.toMatch(/password/i);
  });

  test('TC013_01 elderly updates profile with valid data', async () => {
    const { token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({
      name: 'Margaret Wilson', phoneNumber: '+964 770 111 2222', address: '12 Salim St',
      latitude: 35.56, longitude: 45.43, medicalNotes: 'Diabetes, high blood pressure', emergencyContactPhone: '07705556666',
    });
    expect(res.status).toBe(200);
    expect(res.body.message).toBe('Profile updated successfully');
    expect(res.body.user).toMatchObject({
      name: 'Margaret Wilson', phoneNumber: '+9647701112222', latitude: 35.56, longitude: 45.43,
      medicalNotes: 'Diabetes, high blood pressure', emergencyContactPhone: '07705556666',
    });
  });

  test('caregiver updates experience and specialization', async () => {
    const { token } = await registerAndLogin('caregiver');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({ experienceYears: 8, specialization: 'Dementia care' });
    expect(res.status).toBe(200);
    expect(res.body.user).toMatchObject({ experienceYears: 8, specialization: 'Dementia care' });
  });

  test('field of another role is rejected (caregiver cannot set medical notes)', async () => {
    const { token } = await registerAndLogin('caregiver');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({ medicalNotes: 'x' });
    expect(res.status).toBe(400);
    expect(res.body.error.details).toEqual([{ field: 'medicalNotes', message: 'Not allowed for this role' }]);
  });

  test('email and role cannot be changed through the profile', async () => {
    const { user, token } = await registerAndLogin('family');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({ name: 'New Name', email: 'hacker@test.local', userType: 'admin' });
    expect(res.status).toBe(200);
    expect(res.body.user).toMatchObject({ name: 'New Name', email: user.email, userType: 'family' });
  });

  test('TC013_02 invalid data -> 400 and profile unchanged', async () => {
    const { user, token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({ name: '', phoneNumber: 'abc' });
    expect(res.status).toBe(400);
    const me = await request(app).get('/api/users/me').set(auth(token));
    expect(me.body.user.name).toBe(user.name);
  });

  test('empty update -> 400 Nothing to update', async () => {
    const { token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({});
    expect(res.status).toBe(400);
    expect(res.body.error.message).toBe('Nothing to update');
  });

  test('clearing the optional emergency contact name with an empty string stores NULL', async () => {
    const { token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({ emergencyContactName: '' });
    expect(res.status).toBe(200);
    expect(res.body.user.emergencyContactName).toBeNull();
  });

  test('a required field cannot be cleared (CR-27) -> 400', async () => {
    const { token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me').set(auth(token)).send({ medicalNotes: '' });
    expect(res.status).toBe(400);
    expect(res.body.error.details).toEqual([{ field: 'medicalNotes', message: 'Medical notes is required' }]);
  });

  test('profile requires login -> 401', async () => {
    const res = await request(app).put('/api/users/me').send({ name: 'X Y' });
    expect(res.status).toBe(401);
  });
});

describe('Change password', () => {
  test('wrong current password -> 400', async () => {
    const { token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me/password').set(auth(token))
      .send({ currentPassword: 'Wrong1234', newPassword: 'NewSecret1', confirmNewPassword: 'NewSecret1' });
    expect(res.status).toBe(400);
    expect(res.body.error.message).toBe('Current password is incorrect');
  });

  test('new password must follow the policy', async () => {
    const { user, token } = await registerAndLogin('elderly');
    const res = await request(app).put('/api/users/me/password').set(auth(token))
      .send({ currentPassword: user.password, newPassword: 'short1', confirmNewPassword: 'short1' });
    expect(res.status).toBe(400);
  });

  test('successful change: old password stops working, new one works', async () => {
    const { user, token } = await registerAndLogin('family');
    const res = await request(app).put('/api/users/me/password').set(auth(token))
      .send({ currentPassword: user.password, newPassword: 'NewSecret1', confirmNewPassword: 'NewSecret1' });
    expect(res.status).toBe(200);
    await expect(login(user.email, user.password)).rejects.toThrow(/401/);
    await expect(login(user.email, 'NewSecret1')).resolves.toEqual(expect.any(String));
  });
});
