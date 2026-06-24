import numpy as np
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import os
import urllib.request
from pathlib import Path

_FONTS_DIR = Path(__file__).parent / "fonts"

_FONT_URLS = {
    "manrope-bold.otf": "https://github.com/google/fonts/raw/main/ofl/manrope/static/Manrope-Bold.ttf",
    "manrope-semibold.otf": "https://github.com/google/fonts/raw/main/ofl/manrope/static/Manrope-SemiBold.ttf",
}


def _ensure_fonts():
    _FONTS_DIR.mkdir(exist_ok=True)
    for name, url in _FONT_URLS.items():
        path = _FONTS_DIR / name
        if not path.exists():
            try:
                urllib.request.urlretrieve(url, path)
            except Exception:
                pass


def _load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = _FONTS_DIR / name
    if path.exists():
        try:
            return ImageFont.truetype(str(path), size)
        except Exception:
            pass
    return ImageFont.load_default(size=size)


def _draw_spaced(draw, text, cx, y, font, spacing, fill):
    chars = list(text)
    widths = [font.getlength(c) for c in chars]
    total = sum(widths) + spacing * (len(chars) - 1)
    x = cx - total / 2
    for c, w in zip(chars, widths):
        draw.text((x, y), c, font=font, fill=fill, anchor="lm")
        x += w + spacing


def generate_overlay(
    width=1080,
    height=1920,
    event_name="Applied AI",
    location="PHUKET",
    date=None,
    output_path="_overlay_generated.png",
    position="bottom",
):
    _ensure_fonts()

    if date is None:
        date = datetime.now()
    date_str = date.strftime("%d.%m.%y")

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    max_alpha = int(0.28 * 255)
    arr = np.zeros((height, width, 4), dtype=np.uint8)
    if position == "top":
        grad_end = int(height * 0.45)
        ys = np.arange(0, grad_end)
        t = (grad_end - ys) / grad_end
        alphas = (max_alpha * np.clip(t * 2, 0, 1)).astype(np.uint8)
        arr[:grad_end, :, 3] = alphas[:, None]
    else:
        grad_start = int(height * 0.55)
        ys = np.arange(grad_start, height)
        t = (ys - grad_start) / (height - grad_start)
        alphas = (max_alpha * np.clip(t * 2, 0, 1)).astype(np.uint8)
        arr[grad_start:, :, 3] = alphas[:, None]
    img = Image.alpha_composite(img, Image.fromarray(arr, "RGBA"))

    draw = ImageDraw.Draw(img)

    bold = _load_font("manrope-bold.otf", 115)
    regular = _load_font("manrope-semibold.otf", 52)
    small = _load_font("manrope-semibold.otf", 46)

    WHITE = (255, 255, 255, 255)
    cx = width // 2

    if position == "top":
        name_y = int(height * 0.180)
    else:
        name_y = int(height * 0.760)
    gap_above = 110
    gap_below = 120
    date_nudge = 6

    draw.text((cx, name_y - gap_above + date_nudge), date_str, font=small, fill=WHITE, anchor="mm")
    _draw_spaced(draw, event_name, cx, name_y, bold, spacing=-5, fill=WHITE)
    _draw_spaced(draw, location, cx, name_y + gap_below, regular, spacing=10, fill=WHITE)

    img.save(output_path, "PNG")
    return output_path


if __name__ == "__main__":
    out = generate_overlay(output_path="overlay_test.png")
    print(f"Saved: {out}")
