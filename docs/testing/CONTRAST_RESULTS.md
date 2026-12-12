# WCAG 2.1 contrast of the app colours (NFR-TC04)

Computed by `docs/testing/contrast.py` from the theme file of the app (palette "Fresh Green"). Contrast ratio and limits as defined by WCAG 2.1 success criterion 1.4.3 (AA): 4.5:1 for normal text, 3:1 for large text (18 pt, or 14 pt bold).

**Result: 12 of 13 colour pairs meet WCAG 2.1 AA.**

| Used for | Text | Background | Contrast | Required | Pass / Fail |
|---|---|---|---|---|---|
| Main text on the page background | #1E2A12 | #FFFFFF | 15.05:1 | 4.5:1 | Pass |
| Subtitles and hints on the page background | #55604A | #FFFFFF | 6.65:1 | 4.5:1 | Pass |
| Text on cards and rows | #1E2A12 | #F1F3EE | 13.47:1 | 4.5:1 | Pass |
| Subtitles on cards and rows | #55604A | #F1F3EE | 5.95:1 | 4.5:1 | Pass |
| Green links and outlined buttons | #4A631F | #FFFFFF | 6.78:1 | 4.5:1 | Pass |
| White text on the green buttons | #FFFFFF | #4A631F | 6.78:1 | 4.5:1 | Pass |
| Green text on light-green chips and icon squares | #4A631F | #E8F4DC | 5.95:1 | 4.5:1 | Pass |
| Hints inside input fields | #55604A | #F1F3EE | 5.95:1 | 4.5:1 | Pass |
| White text on the red SOS button and alerts | #FFFFFF | #C62828 | 5.62:1 | 4.5:1 | Pass |
| White text on success banners | #FFFFFF | #2E7D32 | 5.13:1 | 4.5:1 | Pass |
| White text on warning banners | #FFFFFF | #9A5B00 | 5.43:1 | 4.5:1 | Pass |
| Page title on the dark end of the header | #FFFFFF | #304711 | 10.32:1 | 3.0:1 | Pass |
| Page title on the light end of the header | #FFFFFF | #8ABF3B | 2.19:1 | 3.0:1 | Fail |
