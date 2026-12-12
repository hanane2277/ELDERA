# Non-functional requirement tests: results

Produced by `backend/tests/nfr/nfr.js` on 2026-12-12 13:37 UTC. Every value was measured by running the real back end
(Express, Socket.IO, MySQL with the separate `eldera_test` database). Test environment: 12th Gen Intel(R) Core(TM) i7-12650HX, 16 GB RAM, Windows_NT 10.0.26300, Node.js v24.14.1, MySQL 8.4 in Docker, back end and database on the same laptop.

**Result: 4 of 4 measured requirements met.**

| ID | Requirement | Measurement | Result | Pass / Fail |
|---|---|---|---|---|
| NFR-TC01 | Response time of the main functions within 3 seconds | Log in: mean 6 ms, 95th percentile 19 ms, max 19 ms (8 requests)<br>Request a service (with AI recommendation): mean 42 ms, 95th percentile 58 ms, max 72 ms (30 requests)<br>Family dashboard (relative's page): mean 12 ms, 95th percentile 23 ms, max 26 ms (30 requests)<br>Medicine list: mean 3 ms, 95th percentile 4 ms, max 5 ms (30 requests)<br>Notification list: mean 2 ms, 95th percentile 3 ms, max 3 ms (30 requests) | Slowest single request: 72 ms | Pass |
| NFR-TC02 | SOS alert reaches a connected family member within 5 seconds | 10 alerts: mean 90 ms, 95th percentile 108 ms, max 108 ms | Slowest alert: 108 ms | Pass |
| NFR-TC03 | Many requests at the same time without slowing down | 50 simultaneous users x 20 requests = 1000 requests in 1.7 s (587 requests per second)<br>Response time: mean 85 ms, 95th percentile 164 ms, max 174 ms; failed requests: 0 | 95th percentile 164 ms, 0 errors | Pass |
| NFR-TC07 | Unapproved users cannot see another user's protected health information | Family member without an approved link opens the relative's page: HTTP 404 (expected 404)<br>Caregiver without a request opens the elderly user's medicines: HTTP 403 (expected 403)<br>Caregiver without a request opens the elderly user's health readings: HTTP 403 (expected 403)<br>Elderly user calls an administrator function: HTTP 403 (expected 403)<br>Request without a login token: HTTP 401 (expected 401) | 5 of 5 refused as expected | Pass |
