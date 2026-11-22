# Design model of SDD Version 2.0: one package (P001-P012) per module of the SRS, with the real classes of the code.
# 'methods' gives the description / pseudocode of the methods of the main backend class of each package.

VM = 'ViewModel'


def _vm(name, meths, state='uiState: StateFlow'):
    return (name, VM, [f'- {state}'], [f'+ {m}()' for m in meths])


def _repo(name, meths):
    return (name, 'Repository (Android)', [], [f'+ {m}()' for m in meths])


def _api(meths):
    return ('ElderaApi', 'Retrofit interface', [], [f'+ {m}()' for m in meths])


def _routes(name, routes):
    return (name, 'Express router', [], [f'{r}' for r in routes])


def _svc(name, meths):
    return (name, 'Service', [], [f'+ {m}()' for m in meths])


def _brepo(name, meths):
    return (name, 'Repository (SQL)', [], [f'+ {m}()' for m in meths])


MODULES = {
    'P001': dict(
        name='User Authentication Module', ucs=['UC001', 'UC002', 'UC028'],
        android_pkg='ui.screens.auth', android_ui=['SplashScreen', 'LoginScreen', 'RegisterScreen', 'ForgotPasswordScreen', 'LoginViewModel', 'RegisterViewModel', 'ForgotPasswordViewModel'],
        android_repo=['AuthRepository', 'SessionManager'], backend_pkg='modules.auth', backend_mod=['auth.routes', 'auth.schemas', 'auth.service'],
        backend_repo=['userRepository', 'passwordResetRepository', 'utils: jwt, password, mailer'],
        android_classes=[_vm('LoginViewModel', ['onIdentifierChange', 'onPasswordChange', 'login']),
                         _vm('RegisterViewModel', ['selectRole', 'onFormChange', 'register']),
                         _vm('ForgotPasswordViewModel', ['sendCode', 'resetPassword']),
                         _repo('AuthRepository', ['register', 'login', 'forgotPassword', 'resetPassword', 'restoreSession', 'logout']),
                         _api(['register', 'login', 'forgotPassword', 'resetPassword', 'me'])],
        backend_classes=[_routes('auth.routes', ['POST /register', 'POST /login', 'POST /forgot-password', 'POST /reset-password', 'GET /me']),
                         _svc('auth.service', ['register', 'login', 'forgotPassword', 'resetPassword', 'assertUnique']),
                         _brepo('userRepository', ['findByIdentifier', 'findByEmail', 'create', 'updatePasswordHash']),
                         _brepo('passwordResetRepository', ['createForUser', 'findActive', 'addFailedAttempt', 'markUsed', 'countRecent'])],
        methods=[('register(data)', 'Check that email, username and phone are not used (assertUnique); keep only the fields of the chosen role; check the required fields and the password policy; hash the password with bcrypt (cost 12); insert the user (a caregiver gets approval_status = pending); return the public user without a token.'),
                 ('login(identifier, password)', 'Decide the kind of identifier (contains "@" = email, only digits = phone, otherwise username); find the account; if it does not exist or bcrypt.compare fails, throw the same "Incorrect login details" error; if the account is deactivated, refuse; sign a JWT (HS256, 7 days) with the user id and role; return { token, user }.'),
                 ('forgotPassword(identifier)', 'Find the account; if it exists, is active and has fewer than 5 codes in the last hour: cancel older codes, create a random 6-digit code, store only its HMAC-SHA256 hash with expiry now + 15 min, and email the code. Always return the same answer.'),
                 ('resetPassword(identifier, code, newPassword)', 'Find the active code of the account; if it is missing, expired or has 5 failed attempts, refuse; compare the hash, otherwise count a failed attempt; check the password policy; save the new bcrypt hash and mark the code as used.')]),
    'P002': dict(
        name='Profile Management Module', ucs=['UC014'],
        android_pkg='ui.screens.profile', android_ui=['ProfileScreen', 'EditProfileScreen', 'ChangePasswordScreen', 'ProfileViewModel', 'EditProfileViewModel', 'ChangePasswordViewModel'],
        android_repo=['ProfileRepository'], backend_pkg='modules.users', backend_mod=['users.routes', 'users.schemas', 'users.service'], backend_repo=['userRepository'],
        android_classes=[_vm('EditProfileViewModel', ['load', 'onFormChange', 'save']), _vm('ChangePasswordViewModel', ['onCurrent', 'onNew', 'onConfirm', 'save']),
                         _repo('ProfileRepository', ['refreshProfile', 'updateProfile', 'changePassword']), _api(['me', 'updateProfile', 'changePassword'])],
        backend_classes=[_routes('users.routes', ['GET /me', 'PUT /me', 'PUT /me/password']), _svc('users.service', ['updateProfile', 'changePassword']),
                         _brepo('userRepository', ['findById', 'update', 'updatePasswordHash'])],
        methods=[('updateProfile(user, changes)', 'Keep only the fields the role may change (pickForRole); refuse email, username and role changes; refuse emptying a required field (missingRequired); check a new phone number is unique; update the row and return the public user.'),
                 ('changePassword(user, current, new)', 'Verify the current password with bcrypt; check the policy (8 to 72 characters, a letter and a digit, no leading or trailing space); save the new hash.')]),
    'P003': dict(
        name='Service Request Module', ucs=['UC005', 'UC006', 'UC012', 'UC013', 'UC022'],
        android_pkg='ui.screens.requests', android_ui=['NewRequestScreen', 'MyRequestsScreen', 'RequestDetailScreen', 'NewRequestViewModel', 'RequestListViewModel', 'RequestDetailViewModel'],
        android_repo=['RequestRepository', 'LocationProvider'], backend_pkg='modules.requests', backend_mod=['requests.routes', 'requests.schemas', 'requests.service'],
        backend_repo=['requestRepository', 'ratingRepository', 'recommendationRepository'],
        android_classes=[_vm('NewRequestViewModel', ['chooseCategory', 'chooseActivity', 'chooseDate', 'chooseTime', 'chooseDuration', 'useCurrentLocation', 'submit']),
                         _vm('RequestDetailViewModel', ['load', 'cancel', 'rate']), _repo('RequestRepository', ['create', 'mine', 'get', 'cancel', 'rate']),
                         _api(['createRequest', 'myRequests', 'request', 'cancelRequest', 'rate'])],
        backend_classes=[_routes('requests.routes', ['POST /requests', 'GET /requests', 'GET /requests/:id', 'POST /:id/cancel', 'POST /:id/rating']),
                         _svc('requests.service', ['createRequest', 'listMine', 'getRequest', 'cancelRequest', 'rateCaregiver']),
                         _brepo('requestRepository', ['create', 'findById', 'listForElderly', 'transition']), _brepo('ratingRepository', ['create', 'refreshCaregiverAverage'])],
        methods=[('createRequest(elderly, data)', 'Validate type, category or activity, time (15 minutes to 60 days ahead), duration (15 to 720 minutes) and GPS position; insert the request as pending; call the recommendation (P004) and store the Top-5; return the request and the recommendations.'),
                 ('cancelRequest(elderly, id)', 'Load the request of this elderly user; allow only pending, recommended or assigned (CR-03); set status cancelled and cancelled_at; expire the open offers; notify the caregiver who was offered or assigned the request.'),
                 ('rateCaregiver(user, id, stars, comment)', 'Allow the owner or an approved family member; the request must be completed and not yet rated; insert the rating (unique per request); recalculate the caregiver\'s rating_avg and rating_count; notify the caregiver.')]),
    'P004': dict(
        name='AI Recommendation Module', ucs=['UC007'],
        android_pkg='ui.screens.requests', android_ui=['RecommendationsScreen', 'RecommendationsViewModel'], android_repo=['RequestRepository'],
        backend_pkg='modules.requests', backend_mod=['recommendation.js', 'requests.service'], backend_repo=['requestRepository', 'recommendationRepository'],
        android_classes=[_vm('RecommendationsViewModel', ['load', 'searchAgain', 'choose', 'cancelRequest']), _repo('RequestRepository', ['recommendations', 'searchAgain', 'select']),
                         _api(['recommendations', 'searchAgain', 'selectCaregiver'])],
        backend_classes=[_svc('requests.service', ['refreshRecommendations', 'getRecommendations', 'selectCaregiver']),
                         ('recommendation', 'Algorithm', ['RADIUS_KM = 10', 'TOP_N = 5', 'WEIGHTS'], ['+ haversineKm()', '+ criteria()', '+ score()', '+ rankCaregivers()']),
                         _brepo('requestRepository', ['findCandidateCaregivers']), _brepo('recommendationRepository', ['replaceForRequest', 'listForRequest', 'setOfferStatus'])],
        methods=[('haversineKm(a, b)', 'Distance in km between two GPS points: 2R·asin(√(sin²(Δφ/2) + cos φ1·cos φ2·sin²(Δλ/2))), R = 6371 km.'),
                 ('criteria(caregiver, request)', 'proximity = 1 − distance/10; rating = rating_avg/5 (0.6 when the caregiver has no rating yet); experience = min(years, 20)/20.'),
                 ('score(criteria)', 'round(100 × (0.4286·proximity + 0.3571·rating + 0.2143·experience)), a value from 0 to 100.'),
                 ('rankCaregivers(candidates, request)', 'Keep candidates within 10 km (the SQL already keeps approved, active, available caregivers not busy at that time); compute criteria and score; sort by score, then higher rating, then shorter distance; return the first 5 with their rank.'),
                 ('selectCaregiver(elderly, id, caregiverId)', 'The caregiver must be in the stored Top-5 and still eligible; mark the offer offered (offered_at = now), set the request to recommended and notify the caregiver.')]),
    'P005': dict(
        name='Caregiver Management Module', ucs=['UC015', 'UC009', 'UC016', 'UC021'],
        android_pkg='ui.screens.requests / home', android_ui=['AvailabilityScreen', 'NewRequestsScreen', 'MyScheduleScreen', 'AvailabilityViewModel', 'RequestListViewModel', 'RequestDetailViewModel'],
        android_repo=['RequestRepository'], backend_pkg='modules.requests', backend_mod=['requests.routes (caregivers)', 'requests.service'], backend_repo=['requestRepository', 'recommendationRepository'],
        android_classes=[_vm('AvailabilityViewModel', ['set', 'locationDenied']), _vm('RequestDetailViewModel', ['accept', 'decline', 'start', 'complete']),
                         _repo('RequestRepository', ['setAvailability', 'offers', 'accept', 'decline', 'start', 'complete']),
                         _api(['setAvailability', 'offers', 'accept', 'decline', 'startService', 'completeService'])],
        backend_classes=[_routes('requests.routes', ['PUT /caregivers/me/availability', 'GET /requests/offers', 'POST /:id/accept', 'POST /:id/decline', 'POST /:id/start', 'POST /:id/complete']),
                         _svc('requests.service', ['setAvailability', 'listOffers', 'acceptOffer', 'declineOffer', 'expireStaleOffers', 'updateProgress']),
                         _brepo('recommendationRepository', ['setOfferStatus', 'listOffersForCaregiver', 'findStaleOffers'])],
        methods=[('acceptOffer(caregiver, id)', 'The offer must be "offered" to this caregiver; set it accepted, set the request assigned with the caregiver; notify the elderly user and the approved family members.'),
                 ('declineOffer(caregiver, id) / expireStaleOffers()', 'Mark the offer declined (or expired after 30 minutes, checked every minute); take the next "waiting" caregiver of the Top-5 who is still eligible and offer the request to them; tell the elderly user; if no one is left, set the request back to pending and tell the elderly user.'),
                 ('updateProgress(caregiver, id, action)', 'start: assigned → in_progress (started_at); complete: in_progress → completed (completed_at); notify the elderly user and family ("You can now rate the service").'),
                 ('setAvailability(caregiver, on, lat, lng)', 'Turning availability on needs a GPS position, which is saved on the user row and used by the recommendation.')]),
    'P006': dict(
        name='Emergency Module', ucs=['UC003'],
        android_pkg='ui.screens.care (SOS)', android_ui=['SosHoldScreen', 'AlertStatusScreen', 'SosAlertScreen', 'SosViewModel', 'SosAlertViewModel'], android_repo=['SosRepository', 'EmergencySms', 'LocationProvider'],
        backend_pkg='modules.sos', backend_mod=['sos.routes', 'sos.service'], backend_repo=['sosRepository', 'familyRepository', 'notifications.notifier'],
        android_classes=[_vm('SosViewModel', ['prepare', 'onLocation', 'raise', 'cancel', 'refresh']), ('EmergencySms', 'Utility', [], ['+ hasPermission()', '+ send()']),
                         _repo('SosRepository', ['preview', 'raise', 'active', 'get', 'cancel', 'resolve']), _api(['sosPreview', 'raiseSos', 'activeSos', 'cancelSos', 'resolveSos'])],
        backend_classes=[_routes('sos.routes', ['GET /preview', 'POST /', 'GET /active', 'GET /:id', 'POST /:id/cancel', 'POST /:id/resolve']),
                         _svc('sos.service', ['preview', 'raise', 'findRecipients', 'cancel', 'resolve', 'active']),
                         _brepo('sosRepository', ['create', 'findActiveForElderly', 'close', 'currentCaregiverIds', 'availableCaregiversWithLocation'])],
        methods=[('findRecipients(elderly, position)', 'Union of: caregivers with an assigned or in-progress request for the elderly user; approved, available caregivers within 10 km (Haversine); all approved family members. Each with the reason it was chosen.'),
                 ('raise(elderly, position)', 'If an alert is active, return it (nobody is told twice); otherwise insert the alert (lat, lng, address, active); notify every recipient (stored, Socket.IO and FCM on the SOS alarm channel); if there is no recipient, return the "please call" message.'),
                 ('cancel(elderly, id) / resolve(helper, id)', 'Close the active alert as cancelled (by the owner) or resolved (by a helper who was told, resolved_by); tell everybody else.'),
                 ('SosViewModel.raise() [Android]', 'Call POST /sos; on a network error (no internet) send an SMS with name, place and map link to the emergency contact through EmergencySms (or open the messages app without permission); on a server error show the hold screen again.')]),
    'P007': dict(
        name='Medication Module', ucs=['UC023', 'UC004'],
        android_pkg='ui.screens.care / reminders', android_ui=['MedicationListScreen', 'MedicationFormScreen', 'ReminderActivity', 'MedicationListViewModel', 'MedicationFormViewModel'],
        android_repo=['MedicationRepository', 'ReminderScheduler', 'ReminderActions'], backend_pkg='modules.medications', backend_mod=['medications.routes', 'medications.service'], backend_repo=['medicationRepository'],
        android_classes=[_vm('MedicationFormViewModel', ['onName', 'onDosage', 'toggleTime', 'save']), ('ReminderScheduler', 'Android alarms', [], ['+ sync()', '+ scheduleDaily()', '+ scheduleFollowUp()', '+ cancelDose()']),
                         ('ReminderActions', 'Android alarms', [], ['+ fire()', '+ taken()', '+ snooze()', '+ noAnswer()', '+ flush()']),
                         _repo('MedicationRepository', ['list', 'add', 'update', 'delete', 'logDose']), _api(['medications', 'addMedication', 'updateMedication', 'deleteMedication', 'logDose'])],
        backend_classes=[_routes('medications.routes', ['GET /', 'POST /', 'PUT /:id', 'DELETE /:id', 'POST /logs', 'GET /history']),
                         _svc('medications.service', ['assertAccess', 'list', 'create', 'update', 'remove', 'logDose', 'history']),
                         _brepo('medicationRepository', ['listForElderly', 'create', 'update', 'deactivate', 'findSchedule', 'saveLog', 'history'])],
        methods=[('assertAccess(user, elderlyId)', 'Allowed: the elderly user, an approved family member, or a caregiver with an assigned or in-progress request for that elderly user; otherwise 403/404.'),
                 ('create / update(user, data)', 'Check 1 to 6 different daily times (HH:mm); save the medicine and its schedule; on update, times that stay keep their id and history, removed times are deleted.'),
                 ('logDose(elderly, log)', 'Insert or update the result of one dose (unique schedule + time); "taken" wins over "missed"; a new missed dose notifies the approved family members once.'),
                 ('ReminderActions.noAnswer() [Android]', 'First time: schedule a second reminder after 15 minutes; second time: record the dose as missed on the phone and send it to the server when online (flush).')]),
    'P008': dict(
        name='Communication Module', ucs=['UC011'],
        android_pkg='ui.screens.care (chat)', android_ui=['ChatContactsScreen', 'ChatScreen', 'ContactsViewModel', 'ChatViewModel'], android_repo=['ChatRepository', 'RealtimeClient'],
        backend_pkg='modules.chat', backend_mod=['chat.routes', 'chat.service', 'realtime.socket'], backend_repo=['chatRepository', 'realtime.hub'],
        android_classes=[_vm('ChatViewModel', ['load', 'onInput', 'onSpoken', 'send']), ('RealtimeClient', 'Socket.IO client', [], ['+ connect()', '+ disconnect()', '+ sendChat()']),
                         _repo('ChatRepository', ['contacts', 'conversation', 'send', 'markRead']), _api(['chatContacts', 'conversation', 'sendMessage', 'markChatRead'])],
        backend_classes=[_routes('chat.routes', ['GET /contacts', 'GET /:userId/messages', 'POST /:userId/messages', 'POST /:userId/read']),
                         _svc('chat.service', ['contacts', 'history', 'send', 'markRead']), _brepo('chatRepository', ['contactsOf', 'summaries', 'create', 'conversation', 'markRead'])],
        methods=[('contacts(user)', 'Elderly: approved family and caregivers who have or had an assigned request; family: their elderly relatives and those caregivers; caregiver: the elderly users and their family. Admins and pending caregivers have no chat.'),
                 ('send(user, to, content)', 'Check that "to" is a contact and the text has 1 to 1000 characters; insert the message; emit it over Socket.IO to the receiver\'s phones; notify (push) when the receiver is not in that conversation.')]),
    'P009': dict(
        name='Notification Module', ucs=['UC017'],
        android_pkg='notify / ui.screens.profile', android_ui=['NotificationsScreen', 'NotificationsViewModel', 'NotificationHelper', 'ElderaMessagingService'], android_repo=['ProfileRepository'],
        backend_pkg='notifications', backend_mod=['notifier', 'push (FCM)', 'realtime.hub'], backend_repo=['notificationRepository', 'deviceTokenRepository'],
        android_classes=[_vm('NotificationsViewModel', ['load']), ('ElderaMessagingService', 'FirebaseMessagingService', [], ['+ onMessageReceived()', '+ onNewToken()']),
                         ('NotificationHelper', 'Android notifications', [], ['+ createChannels()', '+ show()', '+ openAppIntent()']), _api(['notifications', 'unreadCount', 'markNotificationsRead', 'registerDevice'])],
        backend_classes=[_svc('notifier', ['send', 'sendMany', 'deliver']), ('push', 'FCM client', [], ['+ sendToUser()', '+ isEnabled()']), ('hub', 'Socket.IO hub', [], ['+ emitToUser()', '+ isOnline()']),
                         _brepo('notificationRepository', ['create', 'listForUser', 'countUnread', 'markAllRead']), _brepo('deviceTokenRepository', ['save', 'remove', 'listForUser'])],
        methods=[('notifier.send(userId, type, title, message, relatedId)', 'Store the notification (in-app list); emit it over Socket.IO to the user\'s connected phones; send an FCM data message to every device token of the user (when FCM is configured); remove tokens that FCM reports as invalid.'),
                 ('ElderaMessagingService.onMessageReceived() [Android]', 'Build the notification itself from the data (SOS uses the loud alarm channel); tapping it opens the related screen.')]),
    'P010': dict(
        name='Family Monitoring Module', ucs=['UC018', 'UC024', 'UC008'],
        android_pkg='ui.screens.family', android_ui=['LinkRelativeScreen', 'MyFamilyScreen', 'FamilyDashboardScreen', 'LinksViewModel', 'FamilyDashboardViewModel'], android_repo=['FamilyRepository'],
        backend_pkg='modules.family', backend_mod=['family.routes (links, family)', 'family.service'], backend_repo=['familyRepository', 'monitoringRepository'],
        android_classes=[_vm('LinksViewModel', ['onIdentifier', 'onRelationship', 'send', 'answer', 'remove']), _vm('FamilyDashboardViewModel', ['load']),
                         _repo('FamilyRepository', ['requestLink', 'links', 'answer', 'remove', 'overview']), _api(['requestLink', 'links', 'answerLink', 'removeLink', 'familyOverview'])],
        backend_classes=[_routes('family.routes', ['POST /links', 'GET /links', 'POST /links/:id/answer', 'DELETE /links/:id', 'GET /family/elderly/:id/overview']),
                         _svc('family.service', ['requestLink', 'list', 'respond', 'removeLink', 'overview', 'buildUpdates']),
                         _brepo('familyRepository', ['findPair', 'request', 'answer', 'remove', 'listForFamily', 'listForElderly']),
                         _brepo('monitoringRepository', ['recentRequests', 'recentAlerts', 'recentDoses', 'dailyDoseCount', 'nextRequest'])],
        methods=[('requestLink(family, identifier, relationship)', 'Find an active elderly account by email, phone or username (otherwise the same 404); refuse if already linked or waiting (409); insert the link as pending; notify the elderly user.'),
                 ('respond(elderly, linkId, decision)', 'The link must be pending and belong to the elderly user; set approved or rejected with responded_at; notify the family member.'),
                 ('overview(family, elderlyId)', 'Check an approved link; collect the active SOS, today\'s doses (taken of planned, missed), the next care visit, today\'s mood, the latest health readings, the wellbeing assessment (P011) and the updates of the last 14 days, newest first.')]),
    'P011': dict(
        name='Wellbeing and Health Module', ucs=['UC025', 'UC027', 'UC026'],
        android_pkg='ui.screens.care / family', android_ui=['MoodCard', 'MyHealthScreen', 'WellbeingCard', 'MoodViewModel', 'HealthViewModel'], android_repo=['MoodRepository', 'HealthRepository'],
        backend_pkg='modules.mood / health / wellbeing', backend_mod=['mood.routes', 'health.routes', 'health.service', 'wellbeing.model', 'wellbeing.service'],
        backend_repo=['SQL on mood_checkin, health_reading, wellbeing_alert'],
        android_classes=[_vm('MoodViewModel', ['load', 'pick']), _vm('HealthViewModel', ['load', 'addBloodPressure', 'addBloodSugar', 'delete']),
                         _repo('HealthRepository', ['readings', 'add', 'delete']), _api(['moodToday', 'saveMood', 'readings', 'addReading', 'deleteReading'])],
        backend_classes=[_routes('mood / health routes', ['GET /moods/today', 'POST /moods', 'GET /vitals/readings', 'POST /vitals/readings', 'DELETE /vitals/readings/:id']),
                         _svc('health.service', ['classify', 'add', 'list', 'latest', 'remove']),
                         ('wellbeing.model', 'Algorithm', ['WEIGHTS', 'LEVELS', 'WINDOW_DAYS = 3', 'SOS_DAYS = 7'], ['+ assessSignals()']),
                         _svc('wellbeing.service', ['assess', 'checkOne', 'runChecks', 'touch'])],
        methods=[('classify(reading)', 'Blood pressure: high if top ≥ 140 or bottom ≥ 90, low if top < 90 or bottom < 60. Sugar: low < 70; high > 130 before eating, > 180 after a meal, > 200 at another time; otherwise normal.'),
                 ('assessSignals(signals)', 'mood = (not well days + 0.3 × okay days)/3; medicines = missed/due doses (3 days); sos = min(alerts not cancelled in 7 days/2, 1); use = 0 (< 24 h), 0.5 (24-48 h), 1 (more), unknown = 0; health = out-of-range/readings (3 days). score = round(30·mood + 25·medicines + 15·sos + 15·use + 15·health); level low < 30, medium 30-59, high ≥ 60; one sentence per factor > 0.'),
                 ('checkOne(elderly) / runChecks()', 'Every 15 minutes (and after a mood answer): assess; if medium or high and not alerted today at this level (or rising to high), save a wellbeing_alert and notify the approved family. After 12:00 with no app use and no mood answer today, send one "no news" alert that day.'),
                 ('touch(user)', 'Called by the authentication middleware: update users.last_active_at at most every 5 minutes.')]),
    'P012': dict(
        name='Admin Module', ucs=['UC010', 'UC019', 'UC020'],
        android_pkg='ui.screens.admin', android_ui=['AdminPanelScreen (Users, Pending, Requests)', 'AdminUserDetailScreen', 'AdminUsersViewModel', 'PendingCaregiversViewModel', 'AdminRequestsViewModel'],
        android_repo=['AdminRepository'], backend_pkg='modules.admin', backend_mod=['admin.routes', 'admin.schemas', 'admin.service'], backend_repo=['userRepository', 'monitoringRepository'],
        android_classes=[_vm('AdminUsersViewModel', ['onSearchChange', 'onRoleFilter', 'reload', 'loadMore']), _vm('PendingCaregiversViewModel', ['load', 'decide']),
                         _vm('AdminRequestsViewModel', ['load', 'onStatus', 'onType', 'onSearch']), _repo('AdminRepository', ['listUsers', 'updateUser', 'setActive', 'pendingCaregivers', 'decideCaregiver', 'requests']),
                         _api(['listUsers', 'updateUser', 'deactivateUser', 'activateUser', 'pendingCaregivers', 'decideCaregiver', 'adminRequests'])],
        backend_classes=[_routes('admin.routes', ['GET /users', 'PUT /users/:id', 'PATCH /users/:id/(de)activate', 'GET /caregivers/pending', 'PATCH /caregivers/:id/approval', 'GET /requests']),
                         _svc('admin.service', ['listUsers', 'getUser', 'updateUser', 'setActive', 'decideCaregiver']),
                         _brepo('userRepository', ['list', 'update', 'setActive', 'setApprovalStatus']), _brepo('monitoringRepository', ['listRequests', 'countByStatus'])],
        methods=[('updateUser / setActive(admin, id, ...)', 'Refuse changes to other administrators; keep only the fields of the user\'s role; email and username may be corrected but must stay unique; deactivation is a soft delete (is_active = 0) and can be undone.'),
                 ('decideCaregiver(admin, id, decision, reason)', 'Only pending caregivers; the same decision twice gives 409; save approved or rejected and notify the caregiver with the optional reason.'),
                 ('listRequests(filters)', 'Filter by status and type, search by elderly user, caregiver or request number, page by 20 (max 100), and return the count of requests per status for the filter chips.')]),
}
