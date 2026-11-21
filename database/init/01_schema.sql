-- =====================================================================
-- ELDERA — Smart Elderly Care System using AI
-- Database schema v2 (PSM 2).  MySQL 8.4, InnoDB, utf8mb4.
-- Changes from the PSM 1 ERD are listed in CHANGES.md (section C).
-- All DATETIME values are stored in UTC.
-- =====================================================================

SET NAMES utf8mb4;
SET time_zone = '+00:00';

-- ---------------------------------------------------------------------
-- 1. users  (single table for all 4 roles, distinguished by user_type)
-- ---------------------------------------------------------------------
CREATE TABLE users (
    user_id                 INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    name                    VARCHAR(100)  NOT NULL,
    username                VARCHAR(30)   NOT NULL,          -- login name, lowercase (CR-25)
    email                   VARCHAR(100)  NOT NULL,
    password_hash           VARCHAR(255)  NOT NULL,          -- bcrypt
    phone_number            VARCHAR(20)   NOT NULL,
    user_type               ENUM('elderly','caregiver','family','admin') NOT NULL,
    address                 VARCHAR(255)  NULL,
    latitude                DECIMAL(9,6)  NULL,
    longitude               DECIMAL(9,6)  NULL,
    profile_photo           VARCHAR(255)  NULL,
    is_active               TINYINT(1)    NOT NULL DEFAULT 1, -- 0 = deactivated by admin (soft delete)
    -- elderly
    medical_notes           TEXT          NULL,
    emergency_contact_name  VARCHAR(100)  NULL,
    emergency_contact_phone VARCHAR(20)   NULL,
    last_active_at          DATETIME      NULL,               -- last use of the app (CR-39, "no news" alert)
    -- caregiver
    experience_years        TINYINT UNSIGNED NULL,
    specialization          VARCHAR(100)  NULL,
    is_available            TINYINT(1)    NULL,
    approval_status         ENUM('pending','approved','rejected') NULL,
    rating_avg              DECIMAL(3,2)  NULL,               -- NULL until first rating
    rating_count            INT UNSIGNED  NOT NULL DEFAULT 0,
    -- admin
    admin_permissions       VARCHAR(255)  NULL,
    created_at              DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id),
    UNIQUE KEY uq_users_email (email),
    UNIQUE KEY uq_users_username (username),
    UNIQUE KEY uq_users_phone (phone_number),         -- phone number can be used to log in (CR-25)
    KEY ix_users_type_active (user_type, is_active),
    KEY ix_users_caregiver_match (user_type, approval_status, is_available),
    CONSTRAINT ck_users_lat  CHECK (latitude  IS NULL OR latitude  BETWEEN -90  AND 90),
    CONSTRAINT ck_users_lng  CHECK (longitude IS NULL OR longitude BETWEEN -180 AND 180),
    CONSTRAINT ck_users_rating CHECK (rating_avg IS NULL OR rating_avg BETWEEN 1 AND 5),
    CONSTRAINT ck_users_experience CHECK (experience_years IS NULL OR experience_years <= 60),
    -- approval status exists only for caregivers, and every caregiver has one
    CONSTRAINT ck_users_approval CHECK (
        (user_type =  'caregiver' AND approval_status IS NOT NULL AND is_available IS NOT NULL) OR
        (user_type <> 'caregiver' AND approval_status IS NULL)
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 1b. password_reset  (Forgot Password, CR-26)
--     One-time 6-digit code sent by email; only a hash of the code is stored.
-- ---------------------------------------------------------------------
CREATE TABLE password_reset (
    reset_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id     INT UNSIGNED NOT NULL,
    code_hash   CHAR(64)     NOT NULL,                       -- HMAC-SHA256 of the code
    expires_at  DATETIME     NOT NULL,                       -- 15 minutes after creation
    attempts    TINYINT UNSIGNED NOT NULL DEFAULT 0,         -- wrong guesses (max 5)
    used_at     DATETIME     NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (reset_id),
    KEY ix_reset_user (user_id, created_at),
    CONSTRAINT fk_reset_user FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 2. family_link  (many-to-many family <-> elderly, needs elderly approval)
-- ---------------------------------------------------------------------
CREATE TABLE family_link (
    link_id       INT UNSIGNED NOT NULL AUTO_INCREMENT,
    family_id     INT UNSIGNED NOT NULL,
    elderly_id    INT UNSIGNED NOT NULL,
    relationship  VARCHAR(50)  NOT NULL,
    status        ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
    requested_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    responded_at  DATETIME     NULL,
    PRIMARY KEY (link_id),
    UNIQUE KEY uq_family_link (family_id, elderly_id),
    KEY ix_family_link_elderly (elderly_id, status),
    CONSTRAINT fk_link_family  FOREIGN KEY (family_id)  REFERENCES users (user_id),
    CONSTRAINT fk_link_elderly FOREIGN KEY (elderly_id) REFERENCES users (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 3. service_request  (service and companionship requests)
-- ---------------------------------------------------------------------
CREATE TABLE service_request (
    request_id        INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id        INT UNSIGNED NOT NULL,
    caregiver_id      INT UNSIGNED NULL,                    -- set when a caregiver accepts
    request_type      ENUM('service','companionship') NOT NULL,
    service_category  VARCHAR(50)  NULL,                    -- home_cleaning, medical_help, grocery_help, transportation
    activity          VARCHAR(100) NULL,                    -- companionship preferred activity
    description       TEXT         NULL,
    scheduled_at      DATETIME     NOT NULL,
    duration_minutes  SMALLINT UNSIGNED NOT NULL DEFAULT 60,
    address           VARCHAR(255) NOT NULL,
    latitude          DECIMAL(9,6) NOT NULL,
    longitude         DECIMAL(9,6) NOT NULL,
    status            ENUM('pending','recommended','assigned','in_progress','completed','cancelled')
                      NOT NULL DEFAULT 'pending',
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    started_at        DATETIME     NULL,
    completed_at      DATETIME     NULL,
    cancelled_at      DATETIME     NULL,
    PRIMARY KEY (request_id),
    KEY ix_request_elderly (elderly_id, status),
    KEY ix_request_caregiver (caregiver_id, status),
    KEY ix_request_status (status, scheduled_at),
    CONSTRAINT fk_request_elderly   FOREIGN KEY (elderly_id)   REFERENCES users (user_id),
    CONSTRAINT fk_request_caregiver FOREIGN KEY (caregiver_id) REFERENCES users (user_id),
    CONSTRAINT ck_request_duration CHECK (duration_minutes BETWEEN 15 AND 720),
    CONSTRAINT ck_request_category CHECK (request_type = 'companionship' OR service_category IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 4. caregiver_recommendation  (Top-5 ranked list per request)
-- ---------------------------------------------------------------------
CREATE TABLE caregiver_recommendation (
    recommendation_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    request_id        INT UNSIGNED NOT NULL,
    caregiver_id      INT UNSIGNED NOT NULL,
    elderly_id        INT UNSIGNED NOT NULL,
    score             DECIMAL(5,2) NOT NULL,                -- 0..100
    rank_position     TINYINT UNSIGNED NOT NULL,            -- 1..5  ("rank" is reserved in MySQL 8)
    distance_km       DECIMAL(6,2) NOT NULL,
    offer_status      ENUM('waiting','offered','accepted','declined','expired') NOT NULL DEFAULT 'waiting',
    offered_at        DATETIME     NULL,
    responded_at      DATETIME     NULL,
    generated_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (recommendation_id),
    UNIQUE KEY uq_rec_request_caregiver (request_id, caregiver_id),
    UNIQUE KEY uq_rec_request_rank (request_id, rank_position),
    KEY ix_rec_caregiver_status (caregiver_id, offer_status),
    CONSTRAINT fk_rec_request   FOREIGN KEY (request_id)   REFERENCES service_request (request_id) ON DELETE CASCADE,
    CONSTRAINT fk_rec_caregiver FOREIGN KEY (caregiver_id) REFERENCES users (user_id),
    CONSTRAINT fk_rec_elderly   FOREIGN KEY (elderly_id)   REFERENCES users (user_id),
    CONSTRAINT ck_rec_score CHECK (score BETWEEN 0 AND 100),
    CONSTRAINT ck_rec_rank  CHECK (rank_position BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 5. caregiver_rating  (UC022, one rating per completed request)
-- ---------------------------------------------------------------------
CREATE TABLE caregiver_rating (
    rating_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
    request_id    INT UNSIGNED NOT NULL,
    elderly_id    INT UNSIGNED NOT NULL,
    caregiver_id  INT UNSIGNED NOT NULL,
    stars         TINYINT UNSIGNED NOT NULL,
    comment       VARCHAR(500) NULL,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (rating_id),
    UNIQUE KEY uq_rating_request (request_id),
    KEY ix_rating_caregiver (caregiver_id),
    CONSTRAINT fk_rating_request   FOREIGN KEY (request_id)   REFERENCES service_request (request_id),
    CONSTRAINT fk_rating_elderly   FOREIGN KEY (elderly_id)   REFERENCES users (user_id),
    CONSTRAINT fk_rating_caregiver FOREIGN KEY (caregiver_id) REFERENCES users (user_id),
    CONSTRAINT ck_rating_stars CHECK (stars BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 6. sos_alert
-- ---------------------------------------------------------------------
CREATE TABLE sos_alert (
    alert_id      INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id    INT UNSIGNED NOT NULL,
    latitude      DECIMAL(9,6) NULL,                        -- NULL if GPS unavailable
    longitude     DECIMAL(9,6) NULL,
    address       VARCHAR(255) NULL,
    status        ENUM('active','resolved','cancelled') NOT NULL DEFAULT 'active',
    alert_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at   DATETIME     NULL,
    resolved_by   INT UNSIGNED NULL,
    cancelled_at  DATETIME     NULL,
    PRIMARY KEY (alert_id),
    KEY ix_sos_elderly (elderly_id, status),
    KEY ix_sos_status_time (status, alert_time),
    CONSTRAINT fk_sos_elderly  FOREIGN KEY (elderly_id)  REFERENCES users (user_id),
    CONSTRAINT fk_sos_resolver FOREIGN KEY (resolved_by) REFERENCES users (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 7-9. medication, medication_schedule, medication_log  (UC004, UC023)
-- ---------------------------------------------------------------------
CREATE TABLE medication (
    medication_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id    INT UNSIGNED NOT NULL,
    name          VARCHAR(100) NOT NULL,
    dosage        VARCHAR(50)  NOT NULL,
    instructions  VARCHAR(255) NULL,                        -- e.g. "Take with food"
    is_active     TINYINT(1)   NOT NULL DEFAULT 1,
    created_by    INT UNSIGNED NOT NULL,                    -- elderly, family or caregiver
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (medication_id),
    KEY ix_med_elderly (elderly_id, is_active),
    CONSTRAINT fk_med_elderly FOREIGN KEY (elderly_id) REFERENCES users (user_id),
    CONSTRAINT fk_med_creator FOREIGN KEY (created_by) REFERENCES users (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE medication_schedule (
    schedule_id   INT UNSIGNED NOT NULL AUTO_INCREMENT,
    medication_id INT UNSIGNED NOT NULL,
    time_of_day   TIME         NOT NULL,                    -- repeated daily, elderly's local time
    PRIMARY KEY (schedule_id),
    UNIQUE KEY uq_schedule_time (medication_id, time_of_day),
    CONSTRAINT fk_schedule_med FOREIGN KEY (medication_id) REFERENCES medication (medication_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE medication_log (
    log_id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    schedule_id     INT UNSIGNED NOT NULL,
    medication_id   INT UNSIGNED NOT NULL,
    elderly_id      INT UNSIGNED NOT NULL,
    scheduled_for   DATETIME     NOT NULL,                  -- the dose this entry belongs to
    status          ENUM('taken','missed') NOT NULL,
    reminder_count  TINYINT UNSIGNED NOT NULL DEFAULT 1,    -- 1 = first reminder, 2 = auto-repeat
    snooze_count    TINYINT UNSIGNED NOT NULL DEFAULT 0,
    acknowledged_at DATETIME     NULL,                      -- set when status = taken
    recorded_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (log_id),
    UNIQUE KEY uq_log_dose (schedule_id, scheduled_for),   -- idempotent sync from the phone
    KEY ix_log_elderly_time (elderly_id, scheduled_for),
    CONSTRAINT fk_log_schedule FOREIGN KEY (schedule_id)   REFERENCES medication_schedule (schedule_id) ON DELETE CASCADE,
    CONSTRAINT fk_log_med      FOREIGN KEY (medication_id) REFERENCES medication (medication_id),
    CONSTRAINT fk_log_elderly  FOREIGN KEY (elderly_id)    REFERENCES users (user_id),
    CONSTRAINT ck_log_ack CHECK (status <> 'taken' OR acknowledged_at IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 10. notification
-- ---------------------------------------------------------------------
CREATE TABLE notification (
    notification_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id         INT UNSIGNED NOT NULL,
    type            VARCHAR(50)  NOT NULL,   -- sos, reminder, medication_missed, assignment, request_update,
                                             -- chat, approval, link_request, rating
    title           VARCHAR(150) NOT NULL,
    message         TEXT         NOT NULL,
    related_id      INT UNSIGNED NULL,       -- id of the request / alert / link it refers to
    is_read         TINYINT(1)   NOT NULL DEFAULT 0,
    sent_at         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (notification_id),
    KEY ix_notification_user (user_id, is_read, sent_at),
    CONSTRAINT fk_notification_user FOREIGN KEY (user_id) REFERENCES users (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 11. chat_message
-- ---------------------------------------------------------------------
CREATE TABLE chat_message (
    message_id  INT UNSIGNED NOT NULL AUTO_INCREMENT,
    sender_id   INT UNSIGNED NOT NULL,
    receiver_id INT UNSIGNED NOT NULL,
    content     TEXT         NOT NULL,
    sent_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_read     TINYINT(1)   NOT NULL DEFAULT 0,
    PRIMARY KEY (message_id),
    KEY ix_chat_pair (sender_id, receiver_id, sent_at),
    KEY ix_chat_receiver_unread (receiver_id, is_read),
    CONSTRAINT fk_chat_sender   FOREIGN KEY (sender_id)   REFERENCES users (user_id),
    CONSTRAINT fk_chat_receiver FOREIGN KEY (receiver_id) REFERENCES users (user_id),
    CONSTRAINT ck_chat_not_self CHECK (sender_id <> receiver_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 12. device_token  (FCM push tokens, several devices per user)
-- ---------------------------------------------------------------------
CREATE TABLE device_token (
    token_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id     INT UNSIGNED NOT NULL,
    fcm_token   VARCHAR(255) NOT NULL,
    updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (token_id),
    UNIQUE KEY uq_device_token (fcm_token),
    KEY ix_device_user (user_id),
    CONSTRAINT fk_device_user FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 13. mood_checkin  (daily "How do you feel today?", CR-35)
-- ---------------------------------------------------------------------
CREATE TABLE mood_checkin (
    checkin_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id    INT UNSIGNED NOT NULL,
    checkin_date  DATE         NOT NULL,                    -- one answer per day (the elderly user's local date)
    mood          ENUM('good','okay','not_well') NOT NULL,
    updated_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (checkin_id),
    UNIQUE KEY uq_mood_day (elderly_id, checkin_date),
    CONSTRAINT fk_mood_elderly FOREIGN KEY (elderly_id) REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 14. wellbeing_alert  (CR-39: wellbeing insight and "no news" alerts sent to the family)
--     One row per elderly user, kind and day, so the family is told once a day
--     (again only if the level rises from medium to high).
-- ---------------------------------------------------------------------
CREATE TABLE wellbeing_alert (
    alert_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
    elderly_id   INT UNSIGNED NOT NULL,
    kind         ENUM('risk','no_news') NOT NULL,
    alert_date   DATE         NOT NULL,                     -- the elderly user's local day
    level        ENUM('medium','high') NULL,                -- risk alerts only
    score        TINYINT UNSIGNED NULL,                     -- 0-100, risk alerts only
    reasons      TEXT         NULL,
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (alert_id),
    UNIQUE KEY uq_wellbeing_day (elderly_id, kind, alert_date),
    CONSTRAINT fk_wellbeing_elderly FOREIGN KEY (elderly_id) REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 15. health_reading  (CR-41: blood pressure and blood sugar, entered by the
--     elderly user, a family member or the caregiver; feeds the wellbeing score)
-- ---------------------------------------------------------------------
CREATE TABLE health_reading (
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
