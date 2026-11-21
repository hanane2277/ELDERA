# App screenshot helpers (bash). Usage: source tools/screenshots/app.sh
# Works against whatever server the installed app uses (the online server for APK 1.0.4+).
export MSYS_NO_PATHCONV=1
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
ROOT=/c/Users/GPC/Projects/ELDERA
OUT="$ROOT/docs/screenshots"
API=https://api-production-9d0c289e.up.railway.app/api
LOG="${LOG:-$TEMP/eldera-shots.log}"
DEMO_PW=$(grep -o "const PASSWORD = '[^']*'" $ROOT/backend/scripts/seed-demo-caregivers.js | cut -d"'" -f2)
ZAHRA_PW=$(grep -o 'zahra.a` / `[^`]*' $ROOT/docs/testing/SPRINT4_TEST_GUIDE.md | head -1 | sed 's/.*`//')
ADMIN_ID=$(grep -o "ADMIN = { email: '[^']*'" $ROOT/backend/tests/helpers/testUtils.js | cut -d"'" -f2)
ADMIN_PW=$(grep -o "password: '[^']*' }; // from database" $ROOT/backend/tests/helpers/testUtils.js | cut -d"'" -f2)

dump() { "$ADB" shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; "$ADB" shell cat /sdcard/u.xml | tr '>' '\n'; }
texts() { dump | grep -o 'text="[^"]\+"' | sed 's/text="//; s/"$//'; }
has() { texts | grep -qF "$1"; }
center() { dump | grep -F "$1" | head -1 | grep -o 'bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' | grep -o '[0-9]\+' | tr '\n' ' '; }
# tap the element whose node line contains $1 (e.g. 'text="Log In"')
tap() { local b; b=$(center "$1"); set -- $b; if [ -n "$1" ]; then "$ADB" shell input tap $(( ($1+$3)/2 )) $(( ($2+$4)/2 )); else echo "MISSING: $1" | tee -a "$LOG"; fi; }
tapt() { tap "text=\"$1\""; }
# type into the n-th text field on screen (1-based)
field() { local b; b=$(dump | grep 'EditText' | sed -n "${1}p" | grep -o 'bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' | grep -o '[0-9]\+' | tr '\n' ' '); set -- $b; "$ADB" shell input tap $(( ($1+$3)/2 )) $(( ($2+$4)/2 )); }
typein() { field "$1"; sleep 0.3; "$ADB" shell input keyevent MOVE_END; "$ADB" shell input keyevent --longpress DEL >/dev/null 2>&1; for i in $(seq 1 40); do "$ADB" shell input keyevent DEL; done 2>/dev/null; "$ADB" shell input text "$(echo "$2" | sed 's/ /%s/g')"; }
hidekb() { "$ADB" shell input keyevent BACK; sleep 0.5; }
up() { "$ADB" shell input swipe 540 1900 540 ${1:-700} 300; sleep 1; }
down() { "$ADB" shell input swipe 540 600 540 ${1:-1800} 300; sleep 1; }
back() { "$ADB" shell input keyevent BACK; sleep 1.5; }
cap() { "$ADB" exec-out screencap -p > "$OUT/$1.png"; echo "shot $1: $(texts | head -4 | tr '\n' '|' | cut -c1-110)" | tee -a "$LOG"; }
restart() { "$ADB" shell am force-stop com.eldera.app; "$ADB" shell am start -n com.eldera.app/.MainActivity >/dev/null; sleep 6; }
login() { has "Welcome back" || { restart; has "Welcome back" || logout; }; typein 1 "$1"; typein 2 "${2:-$DEMO_PW}"; hidekb; tapt "Log In"; sleep 6; has "Allow" && tapt "Allow"; sleep 1; }
logout() { restart; has "Welcome back" && return; "$ADB" shell input tap 952 185; sleep 3; up 500; tapt "Log Out"; sleep 2; tapt "Log out"; sleep 3; }
api_login() { curl -s -X POST $API/auth/login -H 'Content-Type: application/json' -d "{\"identifier\":\"$1\",\"password\":\"$2\"}" | python -c "import sys,json;print(json.load(sys.stdin).get('token',''))"; }
tapl () 
{ 
    local b;
    b=$(dump | grep -F "text=\"$1\"" | tail -1 | grep -o 'bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' | grep -o '[0-9]\+' | tr '\n' ' ');
    set -- $b;
    "$ADB" shell input tap $(( ($1+$3)/2 )) $(( ($2+$4)/2 ))
}
