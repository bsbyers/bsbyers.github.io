"""Photos for the site, from assets-src/photos/ (not served) to public/assets/photos/.

For each photo: WebP at 1x and 2x, metadata stripped (the source files carry none either), and a night version:
a small dithered duotone (4x4 Bayer, two underlayer colours) shown pixelated in the underlayer. The day tone (warm
paper) is a CSS filter.
Only the photos listed here are published; see HANDOFF.md section F4.
"""
import pathlib

import numpy as np
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets-src" / "photos"
OUT = ROOT / "public" / "assets" / "photos"
# name: width at 1x in CSS pixels
PHOTOS = {"icrs-2024-award": 380, "summit-selfie": 240,
          "ridge-view": 240, "ball-pit": 240, "suit-sunglasses": 220}
# the drawn portrait on /work-with-me/ (ink on transparent, so the page's paper shows through); by night the headshot, dithered
INK, INK_W, INK_NIGHT = "portrait-ink", 300, "headshot-portrait"
DARK, LIGHT = (11, 14, 12), (57, 255, 136)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def clean(im):
    im = ImageOps.exif_transpose(im).convert("RGB")
    return Image.frombytes("RGB", im.size, im.tobytes())  # a fresh image: no EXIF, ICC or XMP carried over


def night(im, width):
    w = max(64, width // 2)
    small = ImageOps.autocontrast(im.resize((w, round(im.height * w / im.width)), Image.BOX).convert("L"), cutoff=2)
    g = np.asarray(small, dtype=np.float32) / 255.0
    th = np.tile(BAYER, (g.shape[0] // 4 + 1, g.shape[1] // 4 + 1))[: g.shape[0], : g.shape[1]]
    on = g > th
    rgb = np.where(on[..., None], np.array(LIGHT, dtype=np.uint8), np.array(DARK, dtype=np.uint8))
    return Image.fromarray(rgb.astype(np.uint8), "RGB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, w in PHOTOS.items():
        im = clean(Image.open(SRC / f"{name}.jpg"))
        for scale in (1, 2):
            ww = min(im.width, w * scale)
            im.resize((ww, round(im.height * ww / im.width)), Image.LANCZOS).save(OUT / f"{name}-{scale}x.webp", "WEBP", quality=74, method=6)
        night(im, w).save(OUT / f"{name}-night.png", optimize=True)
    ink = Image.open(SRC / f"{INK}.png").convert("RGBA")
    for scale in (1, 2, 3):
        ww = INK_W * scale
        ink.resize((ww, round(ink.height * ww / ink.width)), Image.LANCZOS).save(OUT / f"{INK}-{scale}x.webp", "WEBP", quality=70, alpha_quality=80, method=6)
    night(clean(Image.open(SRC / f"{INK_NIGHT}.jpg")), 320).save(OUT / f"{INK_NIGHT}-night.png", optimize=True)
    print(f"photos: {len(PHOTOS)} published, WebP 1x/2x and a night plate each; portrait")


if __name__ == "__main__":
    main()
