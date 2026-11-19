"""
Renders code screenshots for the thesis (Chapter 5 / SDD) straight from the source files,
so every screenshot has the same light theme, font and line numbers.

Each entry: output name, source file (relative to the repository root), first line, last line.
Usage (from the repository root):  python docs/tools/code_shot.py [name ...]
Without names, every screenshot in SHOTS is (re)generated into docs/screenshots/.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import get_lexer_for_filename

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "screenshots"
AND = "android/app/src/main/java/com/eldera/app/"

SHOTS = [
    # Database
    ("s1-db-schema-users", "database/init/01_schema.sql", 11, 57),
    ("s1-db-schema-reset", "database/init/01_schema.sql", 59, 74),
    ("s1-db-schema-request", "database/init/01_schema.sql", 94, 151),
    # Backend
    ("s1-be-auth-middleware", "backend/src/middleware/auth.js", 1, 47),
    ("s1-be-auth-service", "backend/src/modules/auth/auth.service.js", 1, 54),
    ("s1-be-forgot-password", "backend/src/modules/auth/auth.service.js", 56, 104),
    ("s1-be-identifier", "backend/src/repositories/userRepository.js", 32, 52),
    ("s1-be-password", "backend/src/utils/password.js", 1, 22),
    ("s1-be-register-schema", "backend/src/modules/auth/auth.schemas.js", 1, 51),
    ("s1-be-admin-approval", "backend/src/modules/admin/admin.service.js", 47, 74),
    ("s1-be-routes", "backend/src/modules/admin/admin.routes.js", 1, 47),
    ("s1-be-test-code", "backend/tests/api/auth.test.js", 56, 73),
    ("s1-be-test-reset", "backend/tests/api/loginAndReset.test.js", 120, 155),
    # Android
    ("s1-and-api", AND + "data/remote/ElderaApi.kt", 1, 68),
    ("s1-and-safecall", AND + "data/remote/ApiResult.kt", 1, 68),
    ("s1-and-repository", AND + "data/repository/AuthRepository.kt", 1, 56),
    ("s1-and-viewmodel", AND + "ui/screens/auth/LoginViewModel.kt", 1, 51),
    ("s1-and-screen", AND + "ui/screens/auth/LoginScreen.kt", 38, 91),
    ("s1-and-forgot-vm", AND + "ui/screens/auth/ForgotPasswordViewModel.kt", 29, 93),
    ("s1-and-di", AND + "di/AppContainer.kt", 1, 58),
    ("s1-and-nav", AND + "ui/navigation/ElderaNavHost.kt", 29, 80),
    ("s1-and-validators", AND + "util/Validators.kt", 1, 99),
    ("s1-and-tile", AND + "ui/components/Components.kt", 297, 370),
    ("s1-and-speaker", AND + "util/Speaker.kt", 1, 65),
    ("s1-and-test-code", "android/app/src/test/java/com/eldera/app/data/repository/RepositoryApiTest.kt", 59, 76),
]

FONT_SIZE = 22
TITLE_FONT = "C:/Windows/Fonts/segoeui.ttf"


def render(name, rel_path, first, last):
    path = ROOT / rel_path
    lines = path.read_text(encoding="utf-8").splitlines()[first - 1:last]
    code = "\n".join(lines) + "\n"
    formatter = ImageFormatter(
        font_name="Consolas", font_size=FONT_SIZE, style="default",
        line_numbers=True, line_number_start=first, line_number_bg="#F3F3F3", line_number_fg="#8A8A8A",
        line_number_pad=12, line_pad=4, image_pad=18,
    )
    tmp = OUT / f"_{name}.png"
    tmp.write_bytes(highlight(code, get_lexer_for_filename(path.name), formatter))
    body = Image.open(tmp).convert("RGB")
    tmp.unlink()

    # Title bar with the file path and line range, like an editor tab.
    title_h = 46
    img = Image.new("RGB", (body.width, body.height + title_h), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, body.width, title_h - 1), fill="#E8ECEF")
    draw.line((0, title_h - 1, body.width, title_h - 1), fill="#C9D0D6", width=1)
    font = ImageFont.truetype(TITLE_FONT, 20)
    draw.text((16, 11), f"{rel_path}   (lines {first}–{last})", fill="#33414D", font=font)
    img.paste(body, (0, title_h))
    # Thin frame around the whole image.
    ImageDraw.Draw(img).rectangle((0, 0, img.width - 1, img.height - 1), outline="#C9D0D6")
    img.save(OUT / f"{name}.png", optimize=True)
    print(f"{name}.png  {img.width}x{img.height}  ({rel_path} {first}-{last})")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[1:])
    for shot in SHOTS:
        if not wanted or shot[0] in wanted:
            render(*shot)
