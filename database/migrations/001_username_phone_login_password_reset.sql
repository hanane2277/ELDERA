-- =====================================================================
-- Migration 001 (19 Nov 2026): CR-25 login with username / phone, CR-26 Forgot Password.
-- Upgrades a database created with the earlier schema WITHOUT losing its data.
-- A new database (docker compose down -v && up -d) already has these changes
-- from database/init/01_schema.sql and does not need this file.
--
-- Run from the repository root (Git Bash):
--   docker exec -i -e MYSQL_PWD=<root password> eldera-mysql mysql -uroot eldera \
--     < database/migrations/001_username_phone_login_password_reset.sql
-- =====================================================================

SET NAMES utf8mb4;
SET time_zone = '+00:00';

-- 1. Username: existing accounts get one made from their e-mail (e.g. margaret@email.com -> margaret28);
--    the admin gets "admin". Users can see it on their profile; an admin can change it.
ALTER TABLE users ADD COLUMN username VARCHAR(30) NULL AFTER name;
UPDATE users SET username = 'admin' WHERE user_type = 'admin';
UPDATE users
   SET username = LEFT(CONCAT(
         IF(REGEXP_LIKE(LOWER(SUBSTRING_INDEX(email, '@', 1)), '^[a-z]'), '', 'u'),
         REGEXP_REPLACE(LOWER(SUBSTRING_INDEX(email, '@', 1)), '[^a-z0-9._]', ''),
         user_id), 30)
 WHERE username IS NULL;
ALTER TABLE users
  MODIFY COLUMN username VARCHAR(30) NOT NULL,
  ADD UNIQUE KEY uq_users_username (username);

-- 2. Phone number becomes unique so it can be used to log in.
--    (Fails with "Duplicate entry" if two accounts share a number: fix those rows first.)
ALTER TABLE users ADD UNIQUE KEY uq_users_phone (phone_number);

-- 3. One-time reset codes for Forgot Password.
CREATE TABLE IF NOT EXISTS password_reset (
    reset_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id     INT UNSIGNED NOT NULL,
    code_hash   CHAR(64)     NOT NULL,
    expires_at  DATETIME     NOT NULL,
    attempts    TINYINT UNSIGNED NOT NULL DEFAULT 0,
    used_at     DATETIME     NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (reset_id),
    KEY ix_reset_user (user_id, created_at),
    CONSTRAINT fk_reset_user FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
