-- =====================================================================
-- Seed: system administrator (CR-10 — admins are never created through
-- public registration, only seeded here).
--
-- DEVELOPMENT CREDENTIALS (change before any real deployment):
--   email:    admin@eldera.test   (username: admin)
--   password: Admin@12345
-- password_hash = bcrypt(cost 12) of the password above.
-- =====================================================================

INSERT INTO users (name, username, email, password_hash, phone_number, user_type, admin_permissions)
VALUES ('System Administrator',
        'admin',
        'admin@eldera.test',
        '$2a$12$Q9biOWBIdUNsOT/JwYUAbugFpbfgmafzYl6CDVfygUYIAMd84eYTK',
        '0000000000',
        'admin',
        'all');
