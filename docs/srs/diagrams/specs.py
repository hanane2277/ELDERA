# Sequence and activity diagrams redrawn or added for SRS Version 2.0 (same notation as the PSM 1 diagrams).
# Each sequence diagram follows the normal flow first, then the alternative/exception scenarios after a separator.
U, APP, BE, DB = 'User', 'Mobile App', 'Backend Server', 'Database'
E = 'Elderly User'
CG, FM = 'Caregiver', 'Family Member'
P4 = [(U, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box')]
PE = [(E, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box')]

SD = {}
AD = {}

# ------------------------------------------------------------------ UC001 Register
SD['uc001'] = (P4, [
    ('sep', 'Register'),
    ('m', U, APP, 'Selects Register'),
    ('r', APP, U, 'Display role cards'),
    ('m', U, APP, 'Chooses role'),
    ('r', APP, U, 'Display form for the role'),
    ('m', U, APP, 'Enters details and password'),
    ('s', APP, 'Validate input'),
    ('m', APP, BE, 'POST /api/auth/register'),
    ('s', BE, 'Validate and hash password'),
    ('m', BE, DB, 'Check email, username, phone'),
    ('r', DB, BE, 'Not used'),
    ('m', BE, DB, 'Insert user'),
    ('r', DB, BE, 'User created'),
    ('r', BE, APP, '201 Created'),
    ('r', APP, U, 'Show Login screen'),
    ('sep', 'Email, username or phone already used'),
    ('m', APP, BE, 'POST /api/auth/register'),
    ('m', BE, DB, 'Check email, username, phone'),
    ('r', DB, BE, 'Already exists'),
    ('r', BE, APP, '409 Conflict (field)'),
    ('r', APP, U, 'Show error under the field'),
])
AD['uc001'] = [
    ('start',), ('act', 'User selects Register'), ('act', 'User chooses a role'),
    ('act', 'System displays the form\nof the role'), ('act', 'User enters details'),
    ('if', 'Input valid?', [], [('act', 'System shows error\nunder the field'), ('act', 'User corrects input')]),
    ('act', 'System checks email,\nusername and phone'),
    ('if', 'Already used?', [('act', 'System displays\nerror message')], [('act', 'System creates account'),
                                                                        ('act', 'System redirects to\nLogin screen')], ('Yes', 'No')),
    ('end',)]

# ------------------------------------------------------------------ UC002 Login
SD['uc002'] = (P4, [
    ('sep', 'Login'),
    ('m', U, APP, 'Enters email / phone / username\nand password'),
    ('m', APP, BE, 'POST /api/auth/login'),
    ('m', BE, DB, 'Find account by identifier'),
    ('r', DB, BE, 'Account'),
    ('s', BE, 'Check password,\ncreate JWT token'),
    ('r', BE, APP, '200 { token, user }'),
    ('s', APP, 'Save token'),
    ('r', APP, U, 'Show role dashboard'),
    ('sep', 'Invalid credentials'),
    ('m', APP, BE, 'POST /api/auth/login'),
    ('m', BE, DB, 'Find account by identifier'),
    ('r', DB, BE, 'Not found / wrong password'),
    ('r', BE, APP, '401 Incorrect login details'),
    ('r', APP, U, 'Show error message'),
    ('sep', 'Caregiver not approved yet'),
    ('r', BE, APP, '200 { token, user: pending }'),
    ('r', APP, U, 'Show waiting for approval screen'),
])
AD['uc002'] = [
    ('start',), ('act', 'User opens application'),
    ('if', 'Saved login valid?', [], [('act', 'User enters identifier\nand password'), ('act', 'System checks\ncredentials'),
                                      ('if', 'Credentials valid?', [], [('act', 'System displays\nerror message'), ('end',)])]),
    ('if', 'Caregiver pending\napproval?', [('act', 'System displays waiting\nfor approval screen')],
     [('act', 'System displays role\ndashboard')]),
    ('end',)]

# ------------------------------------------------------------------ UC003 Trigger SOS
SD['uc003'] = ([(E, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (CG, 'actor'), (FM, 'actor')], [
    ('sep', 'Trigger SOS'),
    ('m', E, APP, 'Presses SOS card'),
    ('m', APP, BE, 'GET /api/sos/preview'),
    ('r', BE, APP, 'People who will be told'),
    ('r', APP, E, 'Show SOS screen, location'),
    ('m', E, APP, 'Holds SOS button 3 s'),
    ('m', APP, BE, 'POST /api/sos'),
    ('m', BE, DB, 'Record alert with time\nand location'),
    ('r', DB, BE, 'Alert recorded'),
    ('m', BE, DB, 'Get assigned and nearby\ncaregivers, family'),
    ('r', DB, BE, 'Recipients'),
    ('m', BE, CG, 'Send emergency notification'),
    ('m', BE, FM, 'Send emergency notification'),
    ('r', BE, APP, '201 { alert, recipients }'),
    ('r', APP, E, 'Show Alert Status page'),
    ('sep', 'Cancel alert (elderly user is safe)'),
    ('m', E, APP, 'Selects Cancel Alert'),
    ('m', APP, BE, 'POST /api/sos/:id/cancel'),
    ('m', BE, DB, 'Status = cancelled'),
    ('m', BE, CG, 'Send is safe notification'),
    ('m', BE, FM, 'Send is safe notification'),
    ('r', APP, E, 'Show alert cancelled'),
    ('sep', 'No internet connection'),
    ('m', APP, BE, 'POST /api/sos'),
    ('r', BE, APP, 'Network error'),
    ('s', APP, 'Send SMS with place and\nmap link to emergency contact'),
    ('r', APP, E, 'Show Text message sent'),
])
AD['uc003'] = [
    ('start',), ('act', 'Elderly User presses\nSOS card'), ('act', 'System displays SOS screen\nwith location and contacts'),
    ('if', 'Button held 3 s?', [], [('act', 'No alert is sent'), ('end',)]),
    ('if', 'Internet available?', [('act', 'System records alert with\ntimestamp and location'),
                                   ('act', 'System notifies assigned and\nnearby caregivers and family'),
                                   ('act', 'System displays Alert\nStatus page')],
     [('act', 'App sends SMS to the\nemergency contact'), ('act', 'System displays Text\nmessage sent')]),
    ('if', 'User selects\nCancel Alert?', [('act', 'System sets status Cancelled\nand tells everyone')], []),
    ('end',)]

# ------------------------------------------------------------------ UC004 Receive Medication Reminder
SD['uc004'] = ([(E, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (FM, 'actor')], [
    ('sep', 'Reminder acknowledged'),
    ('s', APP, 'Alarm time reached'),
    ('r', APP, E, 'Full-screen reminder,\nread aloud'),
    ('m', E, APP, 'Selects I took it'),
    ('m', APP, BE, 'POST /api/medications/logs (taken)'),
    ('m', BE, DB, 'Save dose result'),
    ('r', DB, BE, 'Saved'),
    ('r', BE, APP, '200 OK'),
    ('r', APP, E, 'Show Taken in Today list'),
    ('sep', 'Reminder ignored twice'),
    ('s', APP, 'Repeat after 15 minutes'),
    ('r', APP, E, 'Second reminder'),
    ('s', APP, 'No answer: record Missed'),
    ('m', APP, BE, 'POST /api/medications/logs (missed)'),
    ('m', BE, DB, 'Save dose result'),
    ('m', BE, FM, 'Send missed medicine alert'),
])
AD['uc004'] = [
    ('start',), ('act', 'App checks reminder\nschedule on the phone'), ('act', 'Reminder time reached'),
    ('act', 'App shows full-screen\nreminder and reads it'),
    ('if', 'User selects\nI took it?', [('act', 'System records Taken\nwith timestamp')],
     [('act', 'Reminder repeats\nafter 15 minutes'),
      ('if', 'Acknowledged?', [('act', 'System records Taken')],
       [('act', 'System records Missed'), ('act', 'System alerts linked\nfamily members')])]),
    ('act', 'Result sent to server\nwhen online'), ('end',)]

# ------------------------------------------------------------------ UC005 / UC006 requests
def _request_sd(kind, form):
    return ([(E, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (CG, 'actor')], [
        ('sep', f'Request {kind}'),
        ('m', E, APP, f'Opens {form}'),
        ('m', E, APP, 'Chooses type, time, address'),
        ('s', APP, 'Validate input, add GPS'),
        ('m', APP, BE, 'POST /api/requests'),
        ('m', BE, DB, 'Save request (Pending)'),
        ('s', BE, 'Recommend caregivers\n(UC007)'),
        ('m', BE, DB, 'Store Top-5'),
        ('r', BE, APP, '201 { request, Top-5 }'),
        ('r', APP, E, 'Show recommended caregivers'),
        ('m', E, APP, 'Selects a caregiver'),
        ('m', APP, BE, 'POST /api/requests/:id/select'),
        ('m', BE, DB, 'Status = Recommended'),
        ('m', BE, CG, 'Send new request offer'),
        ('m', CG, BE, 'Accepts (UC009)'),
        ('m', BE, DB, 'Status = Assigned'),
        ('r', BE, APP, 'Notification: accepted'),
        ('r', APP, E, 'Show Caregiver confirmed'),
        ('sep', 'Caregiver declines or does not answer in 30 minutes'),
        ('m', CG, BE, 'Declines'),
        ('m', BE, DB, 'Offer declined; offer to\nnext caregiver'),
        ('r', BE, APP, 'Notification: sent to next'),
        ('sep', 'No caregiver available'),
        ('r', BE, APP, '201 { request, [] }'),
        ('r', APP, E, 'Show no available caregivers'),
    ])


def _request_ad(form, what):
    return [
        ('start',), ('act', f'Elderly user opens\n{form}'), ('act', f'User enters {what}'),
        ('if', 'Input valid?', [], [('act', 'System displays\nvalidation error'), ('end',)]),
        ('act', 'System recommends\ncaregivers (UC007)'),
        ('if', 'Caregivers found?', [], [('act', 'System displays no\navailable caregivers'), ('end',)]),
        ('act', 'User selects a caregiver'), ('act', 'System offers request\n(status Recommended)'),
        ('if', 'Caregiver accepts?', [('act', 'System sets status\nAssigned'), ('act', 'System notifies\nelderly user')],
         [('act', 'System offers request\nto next caregiver'), ('act', 'System notifies\nelderly user')]),
        ('end',)]


SD['uc005'] = _request_sd('Service', 'service request form')
AD['uc005'] = _request_ad('service request form', 'type, date, time,\nduration, address')
SD['uc006'] = _request_sd('Companionship', 'companionship form')
AD['uc006'] = _request_ad('companionship form', 'activity, date,\ntime and duration')

# ------------------------------------------------------------------ UC007 Recommend Caregiver
SD['uc007'] = (PE, [
    ('sep', 'Recommend Caregiver'),
    ('m', E, APP, 'Submits request'),
    ('m', APP, BE, 'POST /api/requests'),
    ('m', BE, DB, 'Get approved, active,\navailable caregivers'),
    ('r', DB, BE, 'Caregivers with location'),
    ('s', BE, 'Filter: within 10 km,\nnot busy at that time'),
    ('s', BE, 'Score: proximity 42.86 %,\nrating 35.71 %, experience 21.43 %'),
    ('s', BE, 'Rank, keep Top-5'),
    ('m', BE, DB, 'Store recommendations'),
    ('r', BE, APP, 'Top-5 caregivers'),
    ('r', APP, E, 'Show caregiver cards'),
    ('m', E, APP, 'Selects caregiver'),
    ('sep', 'No caregiver available'),
    ('r', BE, APP, 'Empty list'),
    ('r', APP, E, 'Show no available caregivers,\nSearch again'),
])
AD['uc007'] = [
    ('start',), ('act', 'Elderly user submits\nrequest'), ('act', 'System retrieves approved\ncaregivers'),
    ('act', 'System filters: available,\nwithin 10 km, not busy'),
    ('if', 'Any caregiver left?', [('act', 'System scores proximity,\nrating and experience'),
                                   ('act', 'System ranks by score'),
                                   ('act', 'System returns Top-5'), ('act', 'User selects caregiver')],
     [('act', 'System displays no\navailable caregivers')]),
    ('end',)]

# ------------------------------------------------------------------ UC008 View Elderly Updates
SD['uc008'] = ([(FM, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box')], [
    ('sep', 'View Elderly Updates'),
    ('m', FM, APP, 'Opens relative\'s page'),
    ('m', APP, BE, 'GET /api/family/elderly/:id/overview'),
    ('m', BE, DB, 'Check approved link'),
    ('m', BE, DB, 'Get SOS, doses, mood,\nreadings, requests'),
    ('r', DB, BE, 'Data'),
    ('s', BE, 'Calculate wellbeing\n(UC026)'),
    ('r', BE, APP, 'Overview'),
    ('r', APP, FM, 'Show wellbeing, mood, medicines,\nreadings, last 14 days'),
    ('m', FM, APP, 'Selects an update'),
    ('r', APP, FM, 'Show details'),
    ('sep', 'No updates'),
    ('r', APP, FM, 'Show no updates available'),
])
AD['uc008'] = [
    ('start',), ('act', 'Family member opens\nrelative\'s page'), ('act', 'System retrieves activity\nand care status'),
    ('if', 'Updates available?', [('act', 'System displays wellbeing,\nmood, medicines, readings'),
                                  ('act', 'System displays updates\nof last 14 days'),
                                  ('if', 'Select an update?', [('act', 'System displays details')], [])],
     [('act', 'System displays no\nupdates available')]),
    ('end',)]

# ------------------------------------------------------------------ UC009 Respond to Requests
SD['uc009'] = ([(CG, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (E, 'actor'), (FM, 'actor')], [
    ('sep', 'Accept request'),
    ('m', CG, APP, 'Opens New Requests'),
    ('m', APP, BE, 'GET /api/requests/offers'),
    ('r', BE, APP, 'Offered requests'),
    ('m', CG, APP, 'Selects Accept'),
    ('m', APP, BE, 'POST /api/requests/:id/accept'),
    ('m', BE, DB, 'Status = Assigned'),
    ('m', BE, E, 'Notify: accepted'),
    ('m', BE, FM, 'Notify: caregiver assigned'),
    ('r', BE, APP, '200 OK'),
    ('r', APP, CG, 'Show in My Schedule'),
    ('sep', 'Decline (or no answer within 30 minutes)'),
    ('m', CG, APP, 'Selects Decline'),
    ('m', APP, BE, 'POST /api/requests/:id/decline'),
    ('m', BE, DB, 'Offer declined; next\ncaregiver offered'),
    ('m', BE, E, 'Notify: sent to next caregiver'),
])
AD['uc009'] = [
    ('start',), ('act', 'Caregiver opens\nNew Requests'), ('act', 'System displays\noffered requests'),
    ('act', 'Caregiver views details'),
    ('if', 'Accept?', [('act', 'System sets status\nAssigned'), ('act', 'System notifies elderly\nuser and family')],
     [('act', 'System offers request to\nnext recommended caregiver'),
      ('if', 'Caregiver left?', [('act', 'System notifies\nelderly user')],
       [('act', 'Status back to Pending;\nelderly user told')])]),
    ('end',)]

# ------------------------------------------------------------------ UC013 Cancel Request (sequence only)
SD['uc013'] = ([(E, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (CG, 'actor')], [
    ('sep', 'Cancel Request'),
    ('m', E, APP, 'Opens request, selects Cancel'),
    ('r', APP, E, 'Confirmation prompt'),
    ('m', E, APP, 'Confirms'),
    ('m', APP, BE, 'POST /api/requests/:id/cancel'),
    ('m', BE, DB, 'Check status'),
    ('r', DB, BE, 'Pending / Recommended / Assigned'),
    ('m', BE, DB, 'Status = Cancelled'),
    ('m', BE, CG, 'Notify: request cancelled'),
    ('r', BE, APP, '200 OK'),
    ('r', APP, E, 'Show cancellation confirmation'),
    ('sep', 'Service already started or completed'),
    ('r', DB, BE, 'In Progress / Completed'),
    ('r', BE, APP, '409 cannot cancel'),
    ('r', APP, E, 'Show cannot cancel message'),
])

# ------------------------------------------------------------------ UC018 Link to Elderly User
SD['uc018'] = ([(FM, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (E, 'actor')], [
    ('sep', 'Link to Elderly User'),
    ('m', FM, APP, 'Enters email, phone or\nusername and relationship'),
    ('m', APP, BE, 'POST /api/links'),
    ('m', BE, DB, 'Find elderly user'),
    ('r', DB, BE, 'Elderly user'),
    ('m', BE, DB, 'Create link (Pending)'),
    ('m', BE, E, 'Notify: link request'),
    ('r', BE, APP, '201 Pending'),
    ('r', APP, FM, 'Show waiting for their answer'),
    ('sep', 'Not found / already linked'),
    ('r', BE, APP, '404 / 409'),
    ('r', APP, FM, 'Show not found / already linked'),
])
AD['uc018'] = [
    ('start',), ('act', 'Family member opens\nlink screen'), ('act', 'Enters identifier and\nrelationship'),
    ('act', 'System searches\nelderly user'),
    ('if', 'Found?', [], [('act', 'System displays user\nnot found'), ('end',)]),
    ('if', 'Already linked\nor waiting?', [('act', 'System displays already\nlinked message')],
     [('act', 'System creates link\nrequest (Pending)'), ('act', 'System notifies\nelderly user'),
      ('act', 'System displays waiting\nfor their answer')], ('Yes', 'No')),
    ('end',)]

# ------------------------------------------------------------------ UC021 Update Service Progress
SD['uc021'] = ([(CG, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (E, 'actor'), (FM, 'actor')], [
    ('sep', 'Start and complete service'),
    ('m', CG, APP, 'Opens request in My Schedule'),
    ('m', CG, APP, 'Selects Start Service'),
    ('m', APP, BE, 'POST /api/requests/:id/start'),
    ('m', BE, DB, 'Status = In Progress'),
    ('m', BE, E, 'Notify: service started'),
    ('m', BE, FM, 'Notify: service started'),
    ('r', APP, CG, 'Show In Progress'),
    ('m', CG, APP, 'Selects Complete Service'),
    ('m', APP, BE, 'POST /api/requests/:id/complete'),
    ('m', BE, DB, 'Status = Completed'),
    ('m', BE, E, 'Notify: completed, rate it'),
    ('m', BE, FM, 'Notify: completed, rate it'),
    ('r', APP, CG, 'Show Completed'),
])
AD['uc021'] = [
    ('start',), ('act', 'Caregiver opens\nMy Schedule'), ('act', 'Caregiver selects\nassigned request'),
    ('if', 'Request cancelled?', [('act', 'System displays request\nwas cancelled'), ('end',)], [], ('Yes', 'No')),
    ('act', 'Caregiver selects\nStart Service'), ('act', 'System sets In Progress\nand notifies'),
    ('act', 'Caregiver selects\nComplete Service'), ('act', 'System sets Completed\nand notifies'), ('end',)]

# ------------------------------------------------------------------ UC022 Rate Caregiver
SD['uc022'] = ([(U, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (CG, 'actor')], [
    ('sep', 'Rate Caregiver (elderly user or family member)'),
    ('m', U, APP, 'Opens completed request'),
    ('r', APP, U, 'Show Rate the caregiver'),
    ('m', U, APP, 'Selects stars, comment'),
    ('m', APP, BE, 'POST /api/requests/:id/rating'),
    ('m', BE, DB, 'Save rating'),
    ('m', BE, DB, 'Recalculate average rating'),
    ('m', BE, CG, 'Notify: new rating'),
    ('r', BE, APP, '201 Created'),
    ('r', APP, U, 'Show thank you message'),
    ('sep', 'Already rated'),
    ('r', BE, APP, '409 already rated'),
    ('r', APP, U, 'Show already rated message'),
])
AD['uc022'] = [
    ('start',), ('act', 'User opens completed\nrequest'), ('act', 'System displays\nRate the caregiver'),
    ('if', 'User rates?', [('act', 'User selects stars\nand comment'),
                           ('if', 'Already rated?', [('act', 'System displays already\nrated message')],
                            [('act', 'System saves rating'), ('act', 'System recalculates\naverage, notifies')], ('Yes', 'No'))],
     [('act', 'User leaves the page')]),
    ('end',)]

# ------------------------------------------------------------------ UC023 Manage Medication
SD['uc023'] = ([(U, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box')], [
    ('sep', 'Add medicine'),
    ('m', U, APP, 'Opens Medication, Add medicine'),
    ('m', U, APP, 'Enters name, dosage, times'),
    ('s', APP, 'Validate input'),
    ('m', APP, BE, 'POST /api/medications'),
    ('s', BE, 'Check access (elderly,\napproved family, caregiver)'),
    ('m', BE, DB, 'Save medicine and schedule'),
    ('r', DB, BE, 'Saved'),
    ('r', BE, APP, '201 Created'),
    ('s', APP, 'Schedule reminders\n(elderly phone)'),
    ('r', APP, U, 'Show medicine in list'),
    ('sep', 'No access'),
    ('r', BE, APP, '403 / 404'),
    ('r', APP, U, 'Show access denied'),
])
AD['uc023'] = [
    ('start',), ('act', 'User opens Medication'), ('act', 'System displays list\nand today\'s doses'),
    ('act', 'User enters name,\ndosage and times'),
    ('if', 'Input valid?', [], [('act', 'System displays\nvalidation error'), ('end',)]),
    ('if', 'User allowed?', [('act', 'System saves medicine\nand schedule'), ('act', 'Phone schedules\nreminders')],
     [('act', 'System displays\naccess denied')]),
    ('end',)]

# ------------------------------------------------------------------ UC024 Respond to Link Request
SD['uc024'] = ([(E, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (FM, 'actor')], [
    ('sep', 'Accept link request'),
    ('m', E, APP, 'Opens My Family'),
    ('m', APP, BE, 'GET /api/links'),
    ('r', BE, APP, 'Waiting requests'),
    ('m', E, APP, 'Selects Yes, accept'),
    ('m', APP, BE, 'POST /api/links/:id/answer'),
    ('m', BE, DB, 'Status = Approved'),
    ('m', BE, FM, 'Notify: request accepted'),
    ('r', APP, E, 'Show family member in list'),
    ('sep', 'Decline'),
    ('m', E, APP, 'Selects No, decline'),
    ('m', BE, DB, 'Status = Rejected'),
    ('m', BE, FM, 'Notify: request declined'),
])
AD['uc024'] = [
    ('start',), ('act', 'Elderly user receives\nlink notification'), ('act', 'User opens My Family'),
    ('act', 'System displays waiting\nrequest'),
    ('if', 'Accept?', [('act', 'System sets link\nApproved')], [('act', 'System sets link\nRejected')]),
    ('act', 'System notifies\nfamily member'), ('end',)]

# ------------------------------------------------------------------ UC025 Record Daily Mood
SD['uc025'] = ([(E, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (FM, 'actor')], [
    ('sep', 'Record Daily Mood'),
    ('r', APP, E, 'How do you feel today?'),
    ('m', E, APP, 'Selects Good / Okay / Not well'),
    ('m', APP, BE, 'POST /api/moods'),
    ('m', BE, DB, 'Save answer for today'),
    ('m', BE, FM, 'Notify: mood (Not well = alert)'),
    ('s', BE, 'Check wellbeing (UC026)'),
    ('r', BE, APP, '200 OK'),
    ('r', APP, E, 'Highlight chosen face'),
    ('sep', 'Not saved'),
    ('r', BE, APP, 'Error'),
    ('r', APP, E, 'Show error, previous answer'),
])
AD['uc025'] = [
    ('start',), ('act', 'Elderly user opens\ndashboard'), ('act', 'System displays How do\nyou feel today?'),
    ('act', 'User selects a face'),
    ('if', 'Saved?', [('act', 'System notifies family'),
                      ('if', 'Not well?', [('act', 'Family receives\nmood alert')], []),
                      ('act', 'System updates\nwellbeing score')],
     [('act', 'System displays error,\nprevious answer')]),
    ('end',)]

# ------------------------------------------------------------------ UC026 View Wellbeing Insight
SD['uc026'] = ([(FM, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box')], [
    ('sep', 'Scheduled check (every 15 minutes)'),
    ('m', BE, DB, 'Get mood, doses, SOS,\nlast use, readings'),
    ('r', DB, BE, 'Signals'),
    ('s', BE, 'Score 0-100, level,\nreasons'),
    ('m', BE, DB, 'Alert already sent today?'),
    ('r', DB, BE, 'No'),
    ('m', BE, DB, 'Save wellbeing alert'),
    ('r', BE, FM, 'Wellbeing / no news alert'),
    ('sep', 'Family member opens the relative\'s page'),
    ('m', FM, APP, 'Opens relative\'s page'),
    ('m', APP, BE, 'GET /api/family/elderly/:id/overview'),
    ('s', BE, 'Assess wellbeing'),
    ('r', BE, APP, 'Level, score, reasons'),
    ('r', APP, FM, 'Show Wellbeing card'),
])
AD['uc026'] = [
    ('start',), ('act', 'System collects mood,\ndoses, SOS, use, readings'), ('act', 'System calculates\nweighted score'),
    ('act', 'System sets level\nand reasons'),
    ('if', 'Medium or High?', [('if', 'Already alerted\ntoday at this level?', [],
                                 [('act', 'System alerts\nfamily members')], ('Yes', 'No'))], []),
    ('if', 'After 12:00 with no\nuse and no mood?', [('act', 'System sends no news\nalert (once a day)')], []),
    ('act', 'Family member opens\nrelative\'s page'), ('act', 'System displays\nWellbeing card'), ('end',)]

# ------------------------------------------------------------------ UC027 Record Health Reading
SD['uc027'] = ([(U, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), (FM, 'actor')], [
    ('sep', 'Record Health Reading'),
    ('m', U, APP, 'Opens My Health, Add'),
    ('m', U, APP, 'Enters values and time'),
    ('s', APP, 'Validate input'),
    ('m', APP, BE, 'POST /api/vitals/readings'),
    ('s', BE, 'Classify Low / Normal / High'),
    ('m', BE, DB, 'Save reading'),
    ('r', BE, APP, '201 Created'),
    ('r', APP, U, 'Show reading and chart'),
    ('sep', 'Reading out of range'),
    ('m', BE, FM, 'Notify: reading is high / low'),
    ('s', BE, 'Update wellbeing (UC026)'),
])
AD['uc027'] = [
    ('start',), ('act', 'User opens My Health'), ('act', 'User enters reading'),
    ('if', 'Input valid?', [], [('act', 'System displays\nvalidation error'), ('end',)]),
    ('act', 'System saves and\nclassifies reading'),
    ('if', 'Out of range?', [('act', 'System notifies\nfamily members')], []),
    ('act', 'System displays reading\nand updates chart'), ('end',)]

# ------------------------------------------------------------------ UC028 Reset Password
SD['uc028'] = ([(U, 'actor'), (APP, 'box'), (BE, 'box'), (DB, 'box'), ('Email Service', 'box')], [
    ('sep', 'Request code'),
    ('m', U, APP, 'Forgot your password?,\nenters identifier'),
    ('m', APP, BE, 'POST /api/auth/forgot-password'),
    ('m', BE, DB, 'Find account, save code hash'),
    ('m', BE, 'Email Service', 'Send 6-digit code'),
    ('r', BE, APP, '200 (same answer always)'),
    ('r', APP, U, 'Show code form'),
    ('sep', 'Set new password'),
    ('m', U, APP, 'Enters code, new password'),
    ('m', APP, BE, 'POST /api/auth/reset-password'),
    ('m', BE, DB, 'Check code, save password,\nmark code used'),
    ('r', BE, APP, '200 OK'),
    ('r', APP, U, 'Show Login: password changed'),
    ('sep', 'Wrong or expired code'),
    ('r', BE, APP, '400 invalid code'),
    ('r', APP, U, 'Show error message'),
])
AD['uc028'] = [
    ('start',), ('act', 'User selects Forgot\nyour password?'), ('act', 'User enters email,\nphone or username'),
    ('act', 'System emails 6-digit\ncode if account exists'), ('act', 'User enters code and\nnew password'),
    ('if', 'Code valid and\npassword rules met?', [('act', 'System saves new\npassword'), ('act', 'System displays Login\nwith message')],
     [('act', 'System displays\nerror message')]),
    ('end',)]
