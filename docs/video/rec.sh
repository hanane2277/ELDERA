# Recording helpers for the ELDERA video (source after tools/screenshots/emu.sh).
#   rec_start <name>   starts recording the emulator screen
#   rec_stop  <name>   stops it and copies the clip to $CLIPS/<name>.mp4
CLIPS="${CLIPS:-C:/Users/GPC/OneDrive/Desktop/FYP2/FYP2_documents/video/clips}"
mkdir -p "$CLIPS"
rec_start() {
  "$ADB" shell rm -f /sdcard/rec_$1.mp4
  ("$ADB" shell screenrecord --bit-rate 8000000 --time-limit 170 /sdcard/rec_$1.mp4 >/dev/null 2>&1 &)
  sleep 1.5
}
rec_stop() {
  sleep 1; "$ADB" shell pkill -INT screenrecord; sleep 3
  "$ADB" pull /sdcard/rec_$1.mp4 "$CLIPS/$1.mp4" >/dev/null && echo "clip $1 saved"
}
slow_type() { "$ADB" shell input text "$1"; sleep 0.8; }
swipe_up() { "$ADB" shell input swipe 540 1700 540 900 600; sleep 1.2; }
swipe_down() { "$ADB" shell input swipe 540 900 540 1700 600; sleep 1.2; }
# nth_edit <n>: taps the n-th text field on the screen
nth_edit() { local b; b=$(dump | grep 'EditText' | sed -n "${1}p" | grep -o 'bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' | grep -o '[0-9]\+' | tr '\n' ' '); [ -z "$b" ] && { echo "no field $1"; return 1; }; set -- $b; "$ADB" shell input tap $(( ($1+$3)/2 )) $(( ($2+$4)/2 )); sleep 0.6; }
# field <hint text>: taps the text field whose label/hint contains the text
field() { local b; b=$(dump | grep 'EditText' | grep "$1" | head -1 | grep -o 'bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' | grep -o '[0-9]\+' | tr '\n' ' '); [ -z "$b" ] && { echo "no field $1"; return 1; }; set -- $b; "$ADB" shell input tap $(( ($1+$3)/2 )) $(( ($2+$4)/2 )); sleep 0.6; }
