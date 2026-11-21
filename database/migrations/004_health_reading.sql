-- CR-41 (22 Nov 2026): blood pressure and blood sugar readings. Safe to run on an existing database.
USE eldera;

CREATE TABLE IF NOT EXISTS health_reading (
    reading_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id     INT UNSIGNED NOT NULL,
    type           ENUM('blood_pressure','blood_sugar') NOT NULL,
    systolic       SMALLINT UNSIGNED NULL,                  -- mmHg, blood pressure only
    diastolic      SMALLINT UNSIGNED NULL,
    sugar          SMALLINT UNSIGNED NULL,                  -- mg/dL, blood sugar only
    sugar_context  ENUM('fasting','after_meal','random') NULL,
    status         ENUM('low','normal','high') NOT NULL,
    is_abnormal    TINYINT(1)   NOT NULL DEFAULT 0,         -- status <> normal (used by the wellbeing score)
    note           VARCHAR(255) NULL,
    measured_at    DATETIME     NOT NULL,
    recorded_by    INT UNSIGNED NOT NULL,                   -- elderly user, family member or caregiver
    created_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (reading_id),
    KEY ix_reading_elderly_time (elderly_id, type, measured_at),
    CONSTRAINT fk_reading_elderly  FOREIGN KEY (elderly_id)  REFERENCES users (user_id) ON DELETE CASCADE,
    CONSTRAINT fk_reading_recorder FOREIGN KEY (recorded_by) REFERENCES users (user_id),
    CONSTRAINT ck_reading_values CHECK (
        (type = 'blood_pressure' AND systolic IS NOT NULL AND diastolic IS NOT NULL AND sugar IS NULL) OR
        (type = 'blood_sugar'    AND sugar IS NOT NULL AND systolic IS NULL AND diastolic IS NULL)
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
