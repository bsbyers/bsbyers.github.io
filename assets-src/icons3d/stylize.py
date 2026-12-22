"""3D render passes -> day ink drawing (transparent PNG) and night mono 8-bit (one hue on black)."""
import sys
import numpy as np
from PIL import Image, ImageFilter

INK = (31, 28, 24)
GREEN, BLACK = (57, 255, 136), (11, 14, 12)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

def load(name, mode="RGB"):
    return np.asarray(Image.open(f"out/{name}.png").convert(mode), np.float32)

def edges(s):
    ids = load(f"{s}-id"); nor = load(f"{s}-normal") / 255 * 2 - 1; dep = load(f"{s}-depth", "L") / 255; gl = load(f"{s}-glass", "L") / 255
    e = np.zeros(ids.shape[:2], bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1)):
        a, b = ids, np.roll(np.roll(ids, -dy, 0), -dx, 1)
        e |= np.abs(a - b).sum(-1) > 3                                    # object boundaries and silhouettes
        n2 = np.roll(np.roll(nor, -dy, 0), -dx, 1)
        e |= (nor * n2).sum(-1) < np.cos(np.radians(38))                  # creases
        d2 = np.roll(np.roll(dep, -dy, 0), -dx, 1)
        e |= np.abs(dep - d2) > 0.02                                       # depth jumps
        g2 = np.roll(np.roll(gl, -dy, 0), -dx, 1)
        e |= np.abs(gl - g2) > 0.5                                         # glass outline only
    return e

def day(s, out):
    sh = load(f"{s}-shade", "L") / 255
    mask = load(f"{s}-id").sum(-1) > 0
    e = edges(s)
    eimg = Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    h, w = sh.shape
    yy, xx = np.mgrid[0:h, 0:w]
    rng = np.random.default_rng(7)
    wob = np.sin(yy / 23.0) * 1.2
    hatch1 = ((xx + yy + wob) % 11) < 1.6            # 45 degrees
    hatch2 = ((xx - yy + wob) % 11) < 1.6            # 135 degrees
    hatch3 = ((xx + yy + 5 + wob) % 11) < 1.4        # denser in the deepest shade
    ink = np.asarray(eimg, np.float32) / 255
    ink = np.maximum(ink, (mask & (sh < 0.62) & hatch1) * 0.85)
    ink = np.maximum(ink, (mask & (sh < 0.42) & hatch2) * 0.85)
    ink = np.maximum(ink, (mask & (sh < 0.25) & hatch3) * 0.85)
    a = Image.fromarray((ink * 255).astype(np.uint8)).resize((800, 520), Image.LANCZOS)
    rgba = np.zeros((520, 800, 4), np.uint8); rgba[..., :3] = INK; rgba[..., 3] = np.asarray(a)
    Image.fromarray(rgba, "RGBA").save(out + "-day.png", optimize=True)

def night(s, out, w=160):
    """Pixel art, one hue: flat dither bands instead of noise, a clean silhouette, dark lines on lit faces."""
    sh = Image.open(f"out/{s}-shade.png").convert("L")
    H0 = round(w * sh.height / sh.width)
    g = np.asarray(sh.resize((w, H0), Image.BOX), np.float32) / 255
    m = np.asarray(Image.fromarray(((load(f"{s}-id").sum(-1) > 0) * 255).astype(np.uint8)).resize((w, H0), Image.BOX), np.float32) / 255 > 0.5
    e = np.asarray(Image.fromarray((edges(s) * 255).astype(np.uint8)).resize((w, H0), Image.BOX), np.float32) / 255 > 0.22
    yy, xx = np.mgrid[0:H0, 0:w]
    full = g > 0.78
    half = (g > 0.55) & ((xx + yy) % 2 == 0)
    quarter = (g > 0.32) & (xx % 2 == 0) & (yy % 2 == 0)
    fill = m & (full | half | quarter)
    sil = m & ~np.roll(m, 1, 0) | m & ~np.roll(m, -1, 0) | m & ~np.roll(m, 1, 1) | m & ~np.roll(m, -1, 1)
    on = (fill & ~(e & full)) | sil | (e & ~full & m)
    img = np.where(on[..., None], np.array(GREEN, np.uint8), np.array(BLACK, np.uint8))
    Image.fromarray(img.astype(np.uint8)).save(out + "-night.png")

for s in ["hourglass", "ot", "dome"]:
    day(s, f"final/{s}"); night(s, f"final/{s}")
print("done")
