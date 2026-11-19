"""
Generates the ELDERA Android launcher icon (adaptive icon).

Source artwork: docs/branding/eldera_icon_art_window.png — line illustration of an
elderly woman in a wheelchair by a window, a thread with a heart reaching her
(created with Google Gemini, chosen by the student on 19 Nov 2026; it replaces the
first portrait docs/branding/eldera_icon_art.webp, CR-24).

Adaptive icon rules (Android 8+): each layer is 108x108 dp; the phone shows only
the centre 72 dp (in a circle / squircle / rounded square depending on the phone)
and only a 66 dp circle is guaranteed to be visible. The whole circular artwork is
therefore placed inside that 66 dp safe circle, on a white background, so nothing
of the picture is ever cut off.

Usage (from the repository root):  python docs/branding/make_icon.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "docs" / "branding" / "eldera_icon_art_window.png"
RES = ROOT / "android" / "app" / "src" / "main" / "res"

LAYER_DP = 108          # adaptive icon layer size
ART_DP = 66             # diameter of the artwork = guaranteed-visible safe circle
DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}


def circular_art(diameter: int) -> Image.Image:
    art = Image.open(ART).convert("RGB")
    art = ImageEnhance.Contrast(art).enhance(1.2)          # crisper lines at small sizes
    art = art.resize((diameter, diameter), Image.LANCZOS)
    mask = Image.new("L", (diameter, diameter), 0)
    inset = round(diameter * 0.015)                        # stay just inside the art's own outline
    ImageDraw.Draw(mask).ellipse((inset, inset, diameter - 1 - inset, diameter - 1 - inset), fill=255)
    out = Image.new("RGBA", (diameter, diameter), (0, 0, 0, 0))
    out.paste(art, (0, 0), mask)
    return out


def main() -> None:
    for name, scale in DENSITIES.items():
        layer = round(LAYER_DP * scale)
        diameter = round(ART_DP * scale)
        fg = Image.new("RGBA", (layer, layer), (0, 0, 0, 0))
        offset = (layer - diameter) // 2
        fg.alpha_composite(circular_art(diameter), (offset, offset))
        folder = RES / f"mipmap-{name}"
        folder.mkdir(parents=True, exist_ok=True)
        fg.save(folder / "ic_launcher_foreground.png", optimize=True)
        print(f"{name:8s} {layer}x{layer}px  art {diameter}px  -> {folder / 'ic_launcher_foreground.png'}")

    # Large circular picture for the Splash and Login screens (shown at up to ~200 dp).
    big = RES / "drawable-nodpi"
    big.mkdir(parents=True, exist_ok=True)
    circular_art(640).save(big / "eldera_art.png", optimize=True)
    print(f"artwork  640x640px -> {big / 'eldera_art.png'}")


if __name__ == "__main__":
    main()
