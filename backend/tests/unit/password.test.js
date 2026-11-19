// Unit tests: password policy (CR-10) — equivalence partitioning & boundary values.
const { checkPasswordPolicy, hashPassword, verifyPassword } = require('../../src/utils/password');

describe('Password policy (EP / BVA)', () => {
  test.each([
    ['7 chars (below min boundary)', 'abc1234', 'Password must be at least 8 characters'],
    ['8 chars (min boundary)', 'abcd1234', null],
    ['72 chars (max boundary)', 'a1'.repeat(36), null],
    ['73 chars (above max boundary)', `${'a1'.repeat(36)}a`, 'Password must be at most 72 characters'],
    ['letters only', 'abcdefgh', 'Password must contain at least one digit'],
    ['digits only', '12345678', 'Password must contain at least one letter'],
    ['symbols only', '!@#$%^&*', 'Password must contain at least one letter'],
    ['letters + digits + symbols', 'Abc!1234', null],
    ['empty', '', 'Password must be at least 8 characters'],
    ['leading space', ' Test@1234', 'Password cannot start or end with a space'],
    ['trailing space', 'Test@1234 ', 'Password cannot start or end with a space'],
    ['space inside is allowed', 'Test @1234', null],
    ['not a string', undefined, 'Password is required'],
  ])('%s', (_label, input, expected) => {
    expect(checkPasswordPolicy(input)).toBe(expected);
  });
});

describe('Password hashing (bcrypt)', () => {
  test('hash is not the plain password and verifies correctly', async () => {
    const hash = await hashPassword('Secret123');
    expect(hash).not.toContain('Secret123');
    expect(hash).toMatch(/^\$2[aby]\$/);
    await expect(verifyPassword('Secret123', hash)).resolves.toBe(true);
    await expect(verifyPassword('Secret124', hash)).resolves.toBe(false);
  });

  test('same password gives different hashes (salted)', async () => {
    expect(await hashPassword('Secret123')).not.toBe(await hashPassword('Secret123'));
  });
});
