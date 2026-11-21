# Helpers for driving the emulator. Source this file.
export MSYS_NO_PATHCONV=1
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
SP="${SP:-$TEMP}"
DEMO_PW=$(grep -o "const PASSWORD = '[^']*'" /c/Users/GPC/Projects/ELDERA/backend/scripts/seed-demo-caregivers.js | cut -d"'" -f2)

dump() { "$ADB" shell uiautomator dump /sdcard/u.xml >/dev/null; "$ADB" shell cat /sdcard/u.xml | tr '>' '\n'; }
bnd() { dump | grep "$1" | head -1 | grep -o 'bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' | grep -o '[0-9]\+' | tr '\n' ' '; }
tapc() { set -- $(bnd "$1"); if [ -n "$1" ]; then "$ADB" shell input tap $(( ($1+$3)/2 )) $(( ($2+$4)/2 )); else echo "missing: $1"; fi; }
shot() { "$ADB" exec-out screencap -p > "$1"; }
texts() { dump | grep -o 'text="[^"]\+"' ; }

# login <username> [password]  (password defaults to the demo password from the seed script)
login() {
  local pw="${2:-$DEMO_PW}"
  tapc 'EditText'; sleep 0.5; "$ADB" shell input text "$1"
  local P; P=$(dump | grep 'EditText' | sed -n 2p | grep -o 'bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' | grep -o '[0-9]\+' | tr '\n' ' ')
  set -- $P; "$ADB" shell input tap $(( ($1+$3)/2 )) $(( ($2+$4)/2 )); sleep 0.5
  "$ADB" shell input text "$pw"; "$ADB" shell input keyevent BACK; sleep 1; tapc 'text="Log In"'; sleep 6
}

restart() { "$ADB" shell am force-stop com.eldera.app; "$ADB" shell am start -n com.eldera.app/.MainActivity >/dev/null; sleep 6; }

logout() {
  restart
  "$ADB" shell input tap 952 185; sleep 3; "$ADB" shell input swipe 540 1900 540 500 300; sleep 1
  tapc 'text="Log Out"'; sleep 2; tapc 'text="Log out"'; sleep 3
}
