# NFR-TC04 (supervisor's review): WCAG 2.1 contrast of the text colours of the app, computed from the real theme file
# (android/.../ui/theme/Theme.kt, palette "Fresh Green" used by the app). Writes docs/testing/CONTRAST_RESULTS.md.
#   python contrast.py
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(HERE, '..', '..', 'android', 'app', 'src', 'main', 'java', 'com', 'eldera', 'app', 'ui', 'theme', 'Theme.kt')
src = open(THEME, encoding='utf-8').read()
block = src[src.index('val FreshGreen'):src.index('val ActivePalette')]
pal = {k: v for k, v in re.findall(r'(\w+) = Color\(0xFF([0-9A-Fa-f]{6})\)', block)}
pal.update({k: v for k, v in re.findall(r'^val (\w+) = Color\(0xFF([0-9A-Fa-f]{6})\)', src, re.M)})
pal['White'] = 'FFFFFF'
assert 'ActivePalette: ElderaPalette = Palettes.FreshGreen' in src


def lum(hexc):
    c = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(pal[a]), lum(pal[b])), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# (text colour, background colour, where it is used, large text?)  large = 18 pt, or 14 pt bold (WCAG): limit 3.0, else 4.5
PAIRS = [('textMain', 'background', 'Main text on the page background', False),
         ('textMuted', 'background', 'Subtitles and hints on the page background', False),
         ('textMain', 'card', 'Text on cards and rows', False),
         ('textMuted', 'card', 'Subtitles on cards and rows', False),
         ('primary', 'background', 'Green links and outlined buttons', False),
         ('White', 'primary', 'White text on the green buttons', False),
         ('primary', 'primaryContainer', 'Green text on light-green chips and icon squares', False),
         ('textMuted', 'field', 'Hints inside input fields', False),
         ('White', 'SosRed', 'White text on the red SOS button and alerts', False),
         ('White', 'SuccessGreen', 'White text on success banners', False),
         ('White', 'WarningAmber', 'White text on warning banners', False),
         ('White', 'headerStart', 'Page title on the dark end of the header', True),
         ('White', 'headerEnd', 'Page title on the light end of the header', True)]

rows = []
for fg, bg, where, large in PAIRS:
    r = ratio(fg, bg); need = 3.0 if large else 4.5
    rows.append((where, f'#{pal[fg]}', f'#{pal[bg]}', r, need, r >= need))
ok = sum(1 for r in rows if r[5])
md = ['# WCAG 2.1 contrast of the app colours (NFR-TC04)', '',
      'Computed by `docs/testing/contrast.py` from the theme file of the app (palette "Fresh Green"). Contrast ratio and limits as defined '
      'by WCAG 2.1 success criterion 1.4.3 (AA): 4.5:1 for normal text, 3:1 for large text (18 pt, or 14 pt bold).', '',
      f'**Result: {ok} of {len(rows)} colour pairs meet WCAG 2.1 AA.**', '',
      '| Used for | Text | Background | Contrast | Required | Pass / Fail |', '|---|---|---|---|---|---|']
md += [f'| {w} | {a} | {b} | {r:.2f}:1 | {n}:1 | {"Pass" if p else "Fail"} |' for w, a, b, r, n, p in rows]
open(os.path.join(HERE, 'CONTRAST_RESULTS.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
