"""Generate favicon.png/.ico and logo.png (FLY748 wordmark on brand blue)."""
from PIL import Image, ImageDraw, ImageFont
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLUE = (0, 148, 217, 255)
NAVY = (6, 58, 94, 255)
WHITE = (255, 255, 255, 255)
BOLD = r"C:\Windows\Fonts\arialbd.ttf"


def draw_mark(size, rounded=False):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if rounded:
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=size * 0.22, fill=BLUE)
    else:
        d.ellipse([0, 0, size - 1, size - 1], fill=BLUE)
    # FLY (small, tracked look via spaced letters)
    f1 = ImageFont.truetype(BOLD, int(size * 0.20))
    f2 = ImageFont.truetype(BOLD, int(size * 0.40))
    fly = "F L Y"
    bb = d.textbbox((0, 0), fly, font=f1)
    d.text(((size - (bb[2] - bb[0])) // 2 - bb[0], size * 0.16 - bb[1]), fly, font=f1, fill=WHITE)
    bb = d.textbbox((0, 0), "748", font=f2)
    d.text(((size - (bb[2] - bb[0])) // 2 - bb[0], size * 0.36 - bb[1]), "748", font=f2, fill=WHITE)
    # swoosh underline
    d.line([size * 0.22, size * 0.84, size * 0.78, size * 0.84], fill=WHITE, width=max(2, size // 90))
    return img


draw_mark(64, rounded=True).save(ROOT / "favicon.png")
draw_mark(48, rounded=True).save(ROOT / "favicon.ico", format="ICO", sizes=[(48, 48), (32, 32), (16, 16)])
draw_mark(360, rounded=False).save(ROOT / "logo.png")
print("favicon.png, favicon.ico, logo.png written")
