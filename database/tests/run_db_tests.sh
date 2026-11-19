#!/usr/bin/env bash
# =====================================================================
# ELDERA database tests (schema v2 + admin seed).
# Run from the repository root (Git Bash on Windows):
#     bash database/tests/run_db_tests.sh
# Every test runs inside a transaction that is rolled back, so the
# database is left unchanged.
# =====================================================================
set -u
cd "$(dirname "$0")/../.."

if [ -f .env ]; then set -a; . ./.env; set +a; else set -a; . ./.env.example; set +a; fi
CONTAINER=eldera-mysql
DB="${MYSQL_DATABASE:-eldera}"
PASS=0; FAIL=0

sql() {  # run SQL as root in the eldera database, print result rows
  docker exec -e MYSQL_PWD="$MYSQL_ROOT_PASSWORD" -i "$CONTAINER" \
    mysql -uroot -N -B "$DB" -e "$1" 2>&1
}
ok()   { PASS=$((PASS+1)); printf '  PASS  %s\n' "$1"; }
bad()  { FAIL=$((FAIL+1)); printf '  FAIL  %s\n        -> %s\n' "$1" "$2"; }

expect_value() {  # id+name, sql, expected output
  local out; out=$(sql "$2")
  if [ "$out" = "$3" ]; then ok "$1"; else bad "$1" "expected [$3] got [$out]"; fi
}
expect_ok() {     # id+name, sql (wrapped in a rolled-back transaction)
  local out; out=$(sql "START TRANSACTION; $2; ROLLBACK;")
  if [ $? -eq 0 ] && ! echo "$out" | grep -q '^ERROR'; then ok "$1"; else bad "$1" "$out"; fi
}
expect_fail() {   # id+name, sql, error text that must appear
  local out; out=$(sql "START TRANSACTION; $2; ROLLBACK;")
  if echo "$out" | grep -q "$3"; then ok "$1"; else bad "$1" "expected error containing '$3', got: $out"; fi
}

# fixtures used inside transactions
ELDERLY="INSERT INTO users (name,username,email,password_hash,phone_number,user_type) VALUES ('T Elderly','tuser1','t.elderly@test.local','x','0100000000','elderly'); SET @e = LAST_INSERT_ID()"
CAREGIVER="INSERT INTO users (name,username,email,password_hash,phone_number,user_type,approval_status,is_available,latitude,longitude) VALUES ('T Care','tuser2','t.care@test.local','x','0100000001','caregiver','approved',1,35.5600,45.4300); SET @c = LAST_INSERT_ID()"
FAMILY="INSERT INTO users (name,username,email,password_hash,phone_number,user_type) VALUES ('T Family','tuser3','t.family@test.local','x','0100000002','family'); SET @f = LAST_INSERT_ID()"
REQUEST="INSERT INTO service_request (elderly_id,request_type,service_category,scheduled_at,address,latitude,longitude) VALUES (@e,'service','home_cleaning','2026-12-01 10:00:00','Main St',35.56,45.43); SET @r = LAST_INSERT_ID()"

echo "Waiting for $CONTAINER to be healthy..."
for i in $(seq 1 60); do
  st=$(docker inspect -f '{{.State.Health.Status}}' "$CONTAINER" 2>/dev/null || echo missing)
  [ "$st" = "healthy" ] && break; sleep 2
done
[ "$st" = "healthy" ] || { echo "Container not healthy (status: $st). Run: docker compose up -d"; exit 1; }

USERS_BEFORE=$(sql "SELECT COUNT(*) FROM users")

echo; echo "== Structure"
expect_value "DB01 all 13 tables exist" \
  "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='$DB' AND table_name IN ('users','family_link','service_request','caregiver_recommendation','caregiver_rating','sos_alert','medication','medication_schedule','medication_log','notification','chat_message','device_token','password_reset')" "13"
expect_value "DB02 database uses utf8mb4" \
  "SELECT default_character_set_name FROM information_schema.schemata WHERE schema_name='$DB'" "utf8mb4"
expect_value "DB03 request status enum matches CR-01" \
  "SELECT column_type FROM information_schema.columns WHERE table_schema='$DB' AND table_name='service_request' AND column_name='status'" \
  "enum('pending','recommended','assigned','in_progress','completed','cancelled')"
expect_value "DB04 SOS status enum includes cancelled (CR-06)" \
  "SELECT column_type FROM information_schema.columns WHERE table_schema='$DB' AND table_name='sos_alert' AND column_name='status'" \
  "enum('active','resolved','cancelled')"

echo; echo "== Admin seed (CR-10)"
expect_value "DB05 exactly one admin is seeded" "SELECT COUNT(*) FROM users WHERE user_type='admin'" "1"
expect_value "DB06 admin is active with bcrypt(12) hash" \
  "SELECT CONCAT(email,'|',is_active,'|',LEFT(password_hash,7)) FROM users WHERE user_type='admin'" "admin@eldera.test|1|\$2a\$12\$"

echo; echo "== users constraints"
expect_fail "DB07 duplicate email is rejected" \
  "INSERT INTO users (name,username,email,password_hash,phone_number,user_type) VALUES ('X','tuser4','admin@eldera.test','x','1','elderly')" "Duplicate entry"
expect_fail "DB08 unknown user_type is rejected" \
  "INSERT INTO users (name,username,email,password_hash,phone_number,user_type) VALUES ('X','tuser5','x@test.local','x','1','doctor')" "Data truncated"
expect_fail "DB09 caregiver without approval_status is rejected" \
  "INSERT INTO users (name,username,email,password_hash,phone_number,user_type,is_available) VALUES ('X','tuser6','x@test.local','x','1','caregiver',0)" "ck_users_approval"
expect_fail "DB10 elderly with approval_status is rejected" \
  "INSERT INTO users (name,username,email,password_hash,phone_number,user_type,approval_status) VALUES ('X','tuser7','x@test.local','x','1','elderly','approved')" "ck_users_approval"
expect_ok   "DB11 valid pending caregiver is accepted" \
  "INSERT INTO users (name,username,email,password_hash,phone_number,user_type,approval_status,is_available) VALUES ('X','tuser8','x@test.local','x','1','caregiver','pending',0)"
expect_fail "DB12 latitude out of range is rejected" \
  "INSERT INTO users (name,username,email,password_hash,phone_number,user_type,latitude) VALUES ('X','tuser9','x@test.local','x','1','elderly',91)" "ck_users_lat"

echo; echo "== family_link (CR-08)"
expect_ok   "DB13 one family member can link to two elderly users" \
  "$ELDERLY; $FAMILY; INSERT INTO family_link (family_id,elderly_id,relationship) VALUES (@f,@e,'Son'); INSERT INTO users (name,username,email,password_hash,phone_number,user_type) VALUES ('E2','tuser10','e2@test.local','x','1','elderly'); INSERT INTO family_link (family_id,elderly_id,relationship) VALUES (@f,LAST_INSERT_ID(),'Son')"
expect_fail "DB14 duplicate family link is rejected" \
  "$ELDERLY; $FAMILY; INSERT INTO family_link (family_id,elderly_id,relationship) VALUES (@f,@e,'Son'); INSERT INTO family_link (family_id,elderly_id,relationship) VALUES (@f,@e,'Son')" "Duplicate entry"
expect_value "DB15 new family link defaults to pending" \
  "START TRANSACTION; $ELDERLY; $FAMILY; INSERT INTO family_link (family_id,elderly_id,relationship) VALUES (@f,@e,'Son'); SELECT status FROM family_link WHERE family_id=@f; ROLLBACK" "pending"

echo; echo "== service_request & recommendation (CR-01, CR-04)"
expect_value "DB16 new request defaults to pending" \
  "START TRANSACTION; $ELDERLY; $REQUEST; SELECT status FROM service_request WHERE request_id=@r; ROLLBACK" "pending"
expect_fail "DB17 service request without category is rejected" \
  "$ELDERLY; INSERT INTO service_request (elderly_id,request_type,scheduled_at,address,latitude,longitude) VALUES (@e,'service','2026-12-01 10:00:00','A',1,1)" "ck_request_category"
expect_ok   "DB18 companionship request without category is accepted" \
  "$ELDERLY; INSERT INTO service_request (elderly_id,request_type,activity,scheduled_at,address,latitude,longitude) VALUES (@e,'companionship','Walk in the park','2026-12-01 10:00:00','A',1,1)"
expect_fail "DB19 unknown request status is rejected" \
  "$ELDERLY; $REQUEST; UPDATE service_request SET status='accepted' WHERE request_id=@r" "Data truncated"
expect_fail "DB20 request for a non-existent elderly user is rejected (FK)" \
  "INSERT INTO service_request (elderly_id,request_type,service_category,scheduled_at,address,latitude,longitude) VALUES (999999,'service','home_cleaning','2026-12-01 10:00:00','A',1,1)" "foreign key constraint fails"
expect_fail "DB21 recommendation rank 6 is rejected (Top-5)" \
  "$ELDERLY; $CAREGIVER; $REQUEST; INSERT INTO caregiver_recommendation (request_id,caregiver_id,elderly_id,score,rank_position,distance_km) VALUES (@r,@c,@e,80,6,1.2)" "ck_rec_rank"
expect_fail "DB22 recommendation score above 100 is rejected" \
  "$ELDERLY; $CAREGIVER; $REQUEST; INSERT INTO caregiver_recommendation (request_id,caregiver_id,elderly_id,score,rank_position,distance_km) VALUES (@r,@c,@e,101,1,1.2)" "ck_rec_score"

echo; echo "== rating, SOS, medication, chat"
expect_fail "DB23 rating of 6 stars is rejected" \
  "$ELDERLY; $CAREGIVER; $REQUEST; INSERT INTO caregiver_rating (request_id,elderly_id,caregiver_id,stars) VALUES (@r,@e,@c,6)" "ck_rating_stars"
expect_fail "DB24 second rating for the same request is rejected" \
  "$ELDERLY; $CAREGIVER; $REQUEST; INSERT INTO caregiver_rating (request_id,elderly_id,caregiver_id,stars) VALUES (@r,@e,@c,5); INSERT INTO caregiver_rating (request_id,elderly_id,caregiver_id,stars) VALUES (@r,@e,@c,4)" "Duplicate entry"
expect_ok   "DB25 SOS alert can be cancelled" \
  "$ELDERLY; INSERT INTO sos_alert (elderly_id,latitude,longitude) VALUES (@e,35.56,45.43); UPDATE sos_alert SET status='cancelled', cancelled_at=NOW() WHERE alert_id=LAST_INSERT_ID()"
expect_ok   "DB26 medication with 3 daily times is accepted" \
  "$ELDERLY; INSERT INTO medication (elderly_id,name,dosage,created_by) VALUES (@e,'Metformin','500mg',@e); SET @m=LAST_INSERT_ID(); INSERT INTO medication_schedule (medication_id,time_of_day) VALUES (@m,'08:00'),(@m,'14:00'),(@m,'20:00')"
expect_fail "DB27 'taken' log without acknowledgement time is rejected" \
  "$ELDERLY; INSERT INTO medication (elderly_id,name,dosage,created_by) VALUES (@e,'M','1',@e); SET @m=LAST_INSERT_ID(); INSERT INTO medication_schedule (medication_id,time_of_day) VALUES (@m,'08:00'); INSERT INTO medication_log (schedule_id,medication_id,elderly_id,scheduled_for,status) VALUES (LAST_INSERT_ID(),@m,@e,'2026-12-01 08:00:00','taken')" "ck_log_ack"
expect_fail "DB28 same dose cannot be logged twice" \
  "$ELDERLY; INSERT INTO medication (elderly_id,name,dosage,created_by) VALUES (@e,'M','1',@e); SET @m=LAST_INSERT_ID(); INSERT INTO medication_schedule (medication_id,time_of_day) VALUES (@m,'08:00'); SET @s=LAST_INSERT_ID(); INSERT INTO medication_log (schedule_id,medication_id,elderly_id,scheduled_for,status) VALUES (@s,@m,@e,'2026-12-01 08:00:00','missed'); INSERT INTO medication_log (schedule_id,medication_id,elderly_id,scheduled_for,status) VALUES (@s,@m,@e,'2026-12-01 08:00:00','missed')" "Duplicate entry"
expect_fail "DB29 chat message to yourself is rejected" \
  "$ELDERLY; INSERT INTO chat_message (sender_id,receiver_id,content) VALUES (@e,@e,'hi')" "ck_chat_not_self"

echo; echo "== login names and password reset (CR-25, CR-26)"
expect_fail "DB31 duplicate username is rejected"   "$ELDERLY; INSERT INTO users (name,username,email,password_hash,phone_number,user_type) VALUES ('X','tuser1','x2@test.local','x','0100000009','elderly')" "Duplicate entry"
expect_fail "DB32 duplicate phone number is rejected"   "$ELDERLY; INSERT INTO users (name,username,email,password_hash,phone_number,user_type) VALUES ('X','someone','x2@test.local','x','0100000000','elderly')" "Duplicate entry"
expect_value "DB33 seeded admin has username 'admin'" "SELECT username FROM users WHERE user_type='admin'" "admin"
expect_value "DB34 reset codes are deleted together with their user"   "START TRANSACTION; $ELDERLY; INSERT INTO password_reset (user_id,code_hash,expires_at) VALUES (@e,REPEAT('a',64),NOW()); DELETE FROM users WHERE user_id=@e; SELECT COUNT(*) FROM password_reset WHERE user_id=@e; ROLLBACK" "0"

echo; echo "== Clean-up check"
expect_value "DB30 tests left no extra users behind (all test data rolled back)" "SELECT COUNT(*) FROM users" "$USERS_BEFORE"

echo
echo "Result: $PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
