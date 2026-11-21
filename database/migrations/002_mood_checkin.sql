-- CR-35 (21 Nov 2026): daily mood check-in. Safe to run on an existing database.
USE eldera;

-- ---------------------------------------------------------------------
-- 13. mood_checkin  (daily "How do you feel today?", CR-35)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mood_checkin (
    checkin_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id    INT UNSIGNED NOT NULL,
    checkin_date  DATE         NOT NULL,                    -- one answer per day (the elderly user's local date)
    mood          ENUM('good','okay','not_well') NOT NULL,
    updated_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (checkin_id),
    UNIQUE KEY uq_mood_day (elderly_id, checkin_date),
    CONSTRAINT fk_mood_elderly FOREIGN KEY (elderly_id) REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
