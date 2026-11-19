"""
Runs a command and saves its real output as a terminal-style screenshot for the thesis.

Usage (from the repository root):
    python docs/tools/terminal_shot.py <output-name> <working-dir> <command...> [--tail N]
Example:
    python docs/tools/terminal_shot.py s1-be-tests backend npm test --tail 40
"""
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "screenshots"
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

FONT = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 20)
FONT_B = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 20)
TITLE = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 19)
BG, FG, PROMPT = "#1E1E1E", "#D4D4D4", "#4EC9B0"
GREEN, RED, YELLOW = "#6A9955", "#F14C4C", "#DCDCAA"


def colour(line):
    s = line.strip()
    if re.search(r"\b(PASS|passed|BUILD SUCCESSFUL)\b", line) and not re.search(r"\b[1-9]\d* failed", line):
        return GREEN
    if re.search(r"\b(FAIL|FAILED|failed)\b", line) and not re.search(r"\b0 failed", line):
        return RED
    if s.startswith(("File ", "-----", "All files")):
        return YELLOW
    return FG


def render(name, cwd_label, command, lines):
    pad, lh = 18, 26
    width = max([len(l) for l in lines] + [len(command) + 4, 60]) * 11 + pad * 2
    title_h = 40
    height = title_h + pad * 2 + lh * (len(lines) + 2)
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, width, title_h), fill="#2D2D2D")
    for i, c in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
        d.ellipse((14 + i * 22, 13, 28 + i * 22, 27), fill=c)
    d.text((90, 9), f"Terminal: {cwd_label}", fill="#CCCCCC", font=TITLE)
    y = title_h + pad
    d.text((pad, y), "$ ", fill=PROMPT, font=FONT_B)
    d.text((pad + 24, y), command, fill="#FFFFFF", font=FONT_B)
    y += lh * 2
    for line in lines:
        d.text((pad, y), line, fill=colour(line), font=FONT)
        y += lh
    img.save(OUT / f"{name}.png", optimize=True)
    print(f"{name}.png {width}x{height}")


def main():
    args = sys.argv[1:]
    tail = None
    if "--tail" in args:
        i = args.index("--tail")
        tail = int(args[i + 1])
        del args[i:i + 2]
    name, cwd, *cmd = args
    result = subprocess.run(" ".join(cmd), cwd=ROOT / cwd, shell=True, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    text = ANSI.sub("", result.stdout + result.stderr).replace("\r", "")
    lines = [l.rstrip() for l in text.split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    if tail:
        lines = lines[-tail:]
    render(name, f"ELDERA/{cwd}", " ".join(cmd), lines)
    print(f"exit code {result.returncode}")


if __name__ == "__main__":
    main()
