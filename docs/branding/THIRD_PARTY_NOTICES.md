# Third-party assets

## Fluent Emoji (3D) — Microsoft
- Used for: the picture tiles on the dashboards, the SOS card and the read-aloud speaker button (`android/app/src/main/res/drawable-nodpi/pic_*.png`, e.g. `pic_speaker.png` = "Speaker high volume").
- Sprint 3 additions: `pic_sunrise`, `pic_sun`, `pic_sunset`, `pic_moon` (Crescent moon) for medicine times, `pic_ambulance` for SOS.
- Source: https://github.com/microsoft/fluentui-emoji (folder `assets/<name>/3D/`)
- Licence: MIT

```
MIT License

Copyright (c) Microsoft Corporation.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## ELDERA illustration
- `docs/branding/eldera_icon_art.webp`: illustration of the student's grandmother, created with Google Gemini
  from a family photo (app picture until CR-24). Not for reuse outside this project.
- `docs/branding/eldera_icon_art_window.png` (current app picture since CR-24): line illustration of an elderly woman
  by a window, created with Google Gemini for this project. Used for the launcher icon, Splash and Login screens.
  The first portrait above is no longer used in the app.

## Tabler Icons (outline) — Paweł Kuna
- Used for: the line icons of the dashboards (design A, CR-35) and the mood faces (`android/app/src/main/res/drawable/ic_line_*.xml`, converted from SVG).
- Source: https://tabler.io/icons (npm `@tabler/icons` v3)
- Licence: MIT — Copyright (c) 2020-2024 Paweł Kuna
