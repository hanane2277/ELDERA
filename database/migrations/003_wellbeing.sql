-- CR-39 (22 Nov 2026): wellbeing insight and "no news" alerts. Run once on an existing database.
USE eldera;

ALTER TABLE users ADD COLUMN last_active_at DATETIME NULL AFTER emergency_contact_phone;

CREATE TABLE IF NOT EXISTS wellbeing_alert (
    alert_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id   INT UNSIGNED NOT NULL,
    kind         ENUM('risk','no_news') NOT NULL,
    alert_date   DATE         NOT NULL,
    level        ENUM('medium','high') NULL,
    score        TINYINT UNSIGNED NULL,
    reasons      TEXT         NULL,
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (alert_id),
    UNIQUE KEY uq_wellbeing_day (elderly_id, kind, alert_date),
    CONSTRAINT fk_wellbeing_elderly FOREIGN KEY (elderly_id) REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
