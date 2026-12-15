# Builds the ELDERA video from the slides, the app clips recorded on the emulator and the narration of script.py.
#   python build_video.py <work_dir> <out_dir>
# work_dir holds slides/<visual>.png and clips/<visual>.mp4. Outputs:
#   ELDERA_Video.mp4            draft voice (Windows text-to-speech) + captions
#   ELDERA_Video_my_voice.mp4   when every scene has a recording in work_dir/voice/<scene id>.<m4a|mp3|wav|...>
#   ELDERA_Video_no_voice.mp4   captions only, for the student to record her own voice over it
#   ELDERA_Video_script.txt     the narration with the start time of each scene
import os, subprocess, sys, wave
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
from script import SCENES

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, PAD, MAX_SPEED = 1920, 1080, 30, 0.9, 2.5
DARK, LIME, TEXT, CARD = '#304711', '#8ABF3B', '#1E2A12', '#F1F3EE'
APP_TITLES = {
    'login': ('One App, Four Roles', ['Elderly, family, caregiver, administrator', 'Each role sees its own screens', 'Registration for new users']),
    'register': ('Create an Account', ['Choose the role', 'Caregiver: experience and specialization', 'Reviewed by the administrator']),
    'accessible': ('Designed for Older Users', ['Read aloud on most screens', 'Speak instead of typing', 'Large text, strong contrast']),
    'chat': ('Chat', ['With the caregiver and the family', 'Messages arrive in real time', 'Type, speak or listen']),
    'health': ('Blood Pressure and Sugar', ['Add a reading after measuring', 'Chart of the last 30 days', 'High and low readings marked']),
    'elderly_home': ('Elderly Home and Mood Check', ['Large buttons and clear text', 'Daily "How do you feel?" question', 'Used for the wellbeing check']),
    'request': ('Request a Service', ['Type of help, date and time', 'Short note for the caregiver']),
    'recommend': ('AI Caregiver Recommendation', ['Only free, approved caregivers', 'Ranked by distance, rating, experience', 'The elderly user chooses']),
    'caregiver': ('Caregiver', ['Notification of a new request', 'Accept, chat, complete', 'The elderly user rates the caregiver']),
    'medicine': ('Medicine Reminders', ['Dose and times for each medicine', 'Reminder at each time, mark as taken', 'Missed dose: the family is told']),
    'sos': ('Emergency SOS', ['Press and hold the SOS button', 'Family alerted at once with location', 'No internet: text message instead']),
    'family': ('Family Dashboard', ['SOS alert and location', 'Medicines, requests, health readings', 'Wellbeing over the last days']),
    'admin': ('Administrator', ['Approves new caregivers', 'Manages users', 'Follows all service requests']),
}


def probe(path):
    out = subprocess.run([FF, '-i', path], capture_output=True, text=True).stderr
    h, m, sec = out.split('Duration: ')[1].split(',')[0].split(':')
    return int(h) * 3600 + int(m) * 60 + float(sec)


def prepare_clips(clips):
    # register = register + register2; caregiver = caregiver + rating; medicine = medicine + the end of the reminder;
    # accessible without its last seconds (the speech dialog of the emulator)
    def cat(name, inputs):
        args, fl = [], ''
        for k, (f, ss, to) in enumerate(inputs):
            args += (['-ss', str(ss)] if ss else []) + (['-to', str(to)] if to else []) + ['-i', os.path.join(clips, f)]
            fl += f'[{k}:v]scale=1080:2400,setsar=1,fps={FPS}[v{k}];'
        fl += ''.join(f'[v{k}]' for k in range(len(inputs))) + f'concat=n={len(inputs)}:v=1:a=0[v]'
        run(args + ['-filter_complex', fl, '-map', '[v]', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast',
                    os.path.join(clips, f'{name}_final.mp4')])
    rem = probe(os.path.join(clips, 'reminder.mp4'))
    cat('register', [('register.mp4', 0, 0), ('register2.mp4', 0, 0)])
    cat('caregiver', [('caregiver.mp4', 0, 0), ('rating.mp4', 0, 0)])
    cat('medicine', [('medicine.mp4', 0, 0), ('reminder.mp4', round(rem - 14, 2), 0)])
    cat('accessible', [('accessible.mp4', 0, round(probe(os.path.join(clips, 'accessible.mp4')) - 3.5, 2))])


def run(args):
    subprocess.run([FF, '-y', '-loglevel', 'error'] + args, check=True)


def font(size, bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if bold else 'segoeui.ttf'), size)


VIDEO_EXT = ('mp4', 'mov', 'webm', 'mkv', 'avi')
CAM = 300  # size of the student's camera picture in the corner


def speech_bounds(src):
    # start and end of the speech in a recording (silence below -40 dB is ignored)
    err = subprocess.run([FF, '-i', src, '-af', 'silencedetect=noise=-40dB:d=0.3', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    total = probe(src)
    starts = [float(l.split('silence_start: ')[1].split()[0]) for l in err.splitlines() if 'silence_start: ' in l]
    ends = [float(l.split('silence_end: ')[1].split()[0]) for l in err.splitlines() if 'silence_end: ' in l]
    a = ends[0] if starts and starts[0] <= 0.05 and ends else 0.0
    b = starts[-1] if starts and (len(ends) < len(starts) or ends[-1] >= total - 0.05) else total
    return max(0.0, a - 0.15), min(total, b + 0.25)


TEMPO = float(os.environ.get('TEMPO', '1.0'))   # >1 speaks a little faster (camera picture follows)
GAP = 0.35                                        # longest pause kept between sentences


def speech_segments(src, a, b):
    # parts of [a, b] with speech; the pauses between sentences are shortened to GAP seconds
    err = subprocess.run([FF, '-i', src, '-af', 'silencedetect=noise=-40dB:d=0.45', '-vn', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    starts = [float(l.split('silence_start: ')[1].split()[0]) for l in err.splitlines() if 'silence_start: ' in l]
    ends = [float(l.split('silence_end: ')[1].split()[0]) for l in err.splitlines() if 'silence_end: ' in l]
    segs, t = [], a
    for s0, e0 in zip(starts, ends):
        if s0 <= a or e0 >= b:
            continue
        segs.append((t, s0 + GAP / 2)); t = e0 - GAP / 2
    segs.append((t, b))
    return [(x, y) for x, y in segs if y - x > 0.05]


def own_camera(work, sid, wav, cam):
    # the student's video of a scene: voice/<scene id>.mp4 (or .mov/.webm); its sound becomes the narration and
    # its picture is shown in a corner; long pauses are cut from both so the lips stay in time.
    for ext in VIDEO_EXT:
        src = os.path.join(work, 'voice', f'{sid}.{ext}')
        if os.path.exists(src):
            a, b = speech_bounds(src)
            segs = speech_segments(src, a, b)
            sel = '+'.join(f'between(t,{x:.3f},{y:.3f})' for x, y in segs)
            run(['-i', src, '-vn', '-af', f"aselect='{sel}',asetpts=N/SR/TB,atempo={TEMPO},"
                 'loudnorm=I=-16:TP=-1.5,aresample=44100', '-ac', '1', wav])
            run(['-i', src, '-an', '-vf',
                 f"select='{sel}',setpts=N/FRAME_RATE/TB/{TEMPO},"
                 f"crop='min(iw,ih)':'min(iw,ih)',scale={CAM}:{CAM},pad={CAM + 12}:{CAM + 12}:6:6:color=0x304711,fps={FPS}",
                 '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', cam])
            with wave.open(wav) as w:
                return w.getnframes() / w.getframerate()
    return None


def own_voice(work, sid, path):
    # the student's recording of a scene: voice/<scene id>.m4a/.mp3/.wav/... (any phone recorder format);
    # silence at the start and end is cut and the loudness is made even. Returns its length, or None if not recorded.
    folder = os.path.join(work, 'voice')
    for ext in ('m4a', 'mp3', 'wav', 'aac', 'ogg', 'opus', 'webm', 'amr', '3gp'):
        src = os.path.join(folder, f'{sid}.{ext}')
        if os.path.exists(src):
            trim = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15'
            run(['-i', src, '-af', f'{trim},areverse,{trim},areverse,loudnorm=I=-16:TP=-1.5,aresample=44100',
                 '-ac', '1', path])
            with wave.open(path) as w:
                return w.getnframes() / w.getframerate()
    return None


def speak(text, path):
    ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
          "$s.SelectVoice('Microsoft Zira Desktop'); $s.Rate = 0; $s.SetOutputToWaveFile($env:OUT); $s.Speak($env:TXT); $s.Dispose()")
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True, env={**os.environ, 'OUT': path, 'TXT': text})
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def app_background(visual, path):
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    for x in range(W):
        t = x / W; d.line([(x, 0), (x, H)], fill=tuple(int(a + (b - a) * t) for a, b in zip((0xF1, 0xF3, 0xEE), (0xE8, 0xF4, 0xDC))))
    title, pts = APP_TITLES[visual]
    d.rectangle([0, 0, 18, H], fill=DARK)
    d.text((110, 470), title, font=font(64, True), fill=DARK)
    y = 590
    for p in pts:
        d.ellipse([112, y + 18, 132, y + 38], fill=LIME); d.text((160, y), p, font=font(42), fill=TEXT); y += 90
    d.text((110, 60), 'ELDERA  |  Application demonstration', font=font(28), fill='#55604A')
    im.save(path)


def srt_time(t):
    return f'{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02},{int(t * 1000 % 1000):03}'


def chunks(text, n=14):
    words = text.split(); return [' '.join(words[i:i + n]) for i in range(0, len(words), n)]


def build(work, out):
    tmp = os.path.join(work, 'tmp'); os.makedirs(tmp, exist_ok=True); os.makedirs(out, exist_ok=True)
    prepare_clips(os.path.join(work, 'clips'))
    parts, srt, script, t0, missing = [], [], [], 0.0, []
    for i, (sid, kind, visual, text) in enumerate(SCENES):
        wav = os.path.join(tmp, f'{sid}.wav')
        cam = os.path.join(tmp, f'{sid}_cam.mp4')
        mine = own_camera(work, sid, wav, cam)
        if mine is None:
            cam = None; mine = own_voice(work, sid, wav)
        if mine is None:
            missing.append(sid)
        dur = (mine if mine is not None else speak(text, wav)) + PAD
        seg = os.path.join(tmp, f'{sid}.mp4')
        if kind == 'slide':
            if cam:
                run(['-loop', '1', '-framerate', str(FPS), '-i', os.path.join(work, 'slides', f'{visual}.png'), '-i', cam, '-i', wav,
                     '-filter_complex', f'[0]scale=1600:900,pad={W}:{H}:0:0:color=0xF1F3EE[b];'
                     f'[b][1]overlay=x=W-w-12:y=H-h-12:eof_action=pass,format=yuv420p[v];[2]apad[a]', '-map', '[v]', '-map', '[a]',
                     '-t', f'{dur:.2f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-ar', '44100', '-ac', '2', seg])
            else:
              run(['-loop', '1', '-framerate', str(FPS), '-i', os.path.join(work, 'slides', f'{visual}.png'), '-i', wav,
                 '-filter_complex', f'[0]scale={W}:{H},format=yuv420p[v];[1]apad[a]', '-map', '[v]', '-map', '[a]',
                 '-t', f'{dur:.2f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-ar', '44100', '-ac', '2', seg])
        else:
            bg = os.path.join(tmp, f'{sid}_bg.png'); app_background(visual, bg)
            clip = os.path.join(work, 'clips', f'{visual}.mp4')
            if os.path.exists(os.path.join(work, 'clips', f'{visual}_final.mp4')):
                clip = os.path.join(work, 'clips', f'{visual}_final.mp4')
            # a clip longer than the narration is played faster (at most 2.5x) and the scene is made long enough for it
            clen = probe(clip); dur = max(dur, clen / MAX_SPEED); speed = max(1.0, clen / dur)
            # phone video on the right, 1000 px high; when the clip is shorter than the narration its last frame is held
            camin, camfl, vout = (['-i', cam], f'[m][3]overlay=x=110:y=120:eof_action=pass[c];', '[c]') if cam else ([], '', '[m]')
            run(['-loop', '1', '-framerate', str(FPS), '-i', bg, '-i', clip, '-i', wav] + camin + ['-filter_complex',
                 f'[1]setpts=(PTS-STARTPTS)/{speed:.3f},fps={FPS},scale=-2:1000,tpad=stop_mode=clone:stop_duration=600[p];'
                 f'[0][p]overlay=x=W-w-170:y=(H-h)/2:shortest=0[m];{camfl}{vout}format=yuv420p[v];[2]apad[a]',
                 '-map', '[v]', '-map', '[a]', '-t', f'{dur:.2f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium',
                 '-crf', '20', '-c:a', 'aac', '-ar', '44100', '-ac', '2', seg])
        parts.append(seg)
        cs = chunks(text); step = (dur - PAD) / len(cs)
        for k, c in enumerate(cs):
            srt.append(f'{len(srt) + 1}\n{srt_time(t0 + k * step)} --> {srt_time(t0 + (k + 1) * step)}\n{c}\n')
        script.append(f'[{int(t0 // 60)}:{int(t0 % 60):02}]  {sid}  ({visual})\n{text}\n')
        t0 += dur
        print(f'{sid} {dur:5.1f}s  total {t0 / 60:4.1f} min', flush=True)
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p.replace(os.sep, '/')}'\n" for p in parts))
    joined = os.path.join(tmp, 'joined.mp4'); run(['-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
    srt_path = os.path.join(out, 'ELDERA_Video_captions.srt'); open(srt_path, 'w', encoding='utf-8').write('\n'.join(srt))
    sub = srt_path.replace('\\', '/').replace(':', '\\:')
    style = "FontName=Segoe UI,FontSize=13,PrimaryColour=&H00FFFFFF,BackColour=&H30000000,BorderStyle=4,Outline=0,Shadow=0,MarginV=24,MarginL=45,MarginR=30"
    vf = f"subtitles='{sub}':force_style='{style}'"
    run(['-i', joined, '-vf', vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-c:a', 'copy', os.path.join(out, 'ELDERA_Video.mp4' if missing else 'ELDERA_Video_my_voice.mp4')])
    run(['-i', joined, '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', os.path.join(out, 'ELDERA_Video_no_voice.mp4')])
    open(os.path.join(out, 'ELDERA_Video_script.txt'), 'w', encoding='utf-8').write(
        f'ELDERA video narration ({t0 / 60:.1f} minutes). Each scene starts at the time shown.\n\n' + '\n'.join(script))
    print(f'done: {t0 / 60:.2f} min' + (f'; draft voice used for: {" ".join(missing)}' if missing else '; all scenes in your own voice'))


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
