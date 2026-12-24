"""Render passes (.cache/icons3d) -> public/assets/plates: ink by day, one-colour pixel art at night.

Day:   line weight by importance (silhouette > object > crease), hatching whose direction follows each face,
       cast shadows, one accent colour. WebP with alpha, plus a simplified drawing for list thumbnails.
Night: rendered directly at pixel size (no downscaling), 1-bit: phosphor green or nothing, ordered dither.
Run by hand after shoot.mjs:  python3 assets-src/icons3d/stylize.py [names]
"""
import pathlib, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / ".cache" / "icons3d", ROOT / "public" / "assets" / "plates"
INK, ACC, PAPER = np.array([31, 28, 24.]), np.array([178, 58, 42.]), np.array([253, 250, 243.])
GREEN = (57, 255, 136)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def load(s, tag, k, mode="RGB"):
    return np.asarray(Image.open(SRC / f"{s}-{tag}-{k}.png").convert(mode), np.float32)


def grow(m, r):
    h = r // 2; out = m.copy()                                              # dilate by a square, one axis at a time
    for ax in (0, 1):
        src = out.copy()
        for k in range(1, h + 1):
            out |= np.roll(src, k, ax) | np.roll(src, -k, ax)
    return out


def passes(s, tag):
    ids = load(s, tag, "id"); ids = ids[..., 0] * 65536 + ids[..., 1] * 256 + ids[..., 2]
    d = load(s, tag, "depth"); depth = (d[..., 0] + d[..., 1] / 255) / 255
    meta = load(s, tag, "meta")
    g = SRC / f"{s}-{tag}-glass.png"
    return dict(id=ids, n=load(s, tag, "normal") / 127.5 - 1, z=depth, shade=load(s, tag, "shade", "L") / 255,
                code=np.round(meta[..., 0] / 255 * 5).astype(int), acc=meta[..., 1] > 128, fine=meta[..., 2] > 128, glass=np.asarray(Image.open(g).convert("L")) > 128 if g.exists() else np.zeros(ids.shape, bool))


def lines(p, zstep):
    """(silhouette, object, crease) masks, each one pixel wide."""
    sil = np.zeros(p["id"].shape, bool); obj = sil.copy(); cre = sil.copy()
    for ax in (0, 1):
        r = lambda a: np.roll(a, -1, ax)
        diff = p["id"] != r(p["id"]); bg = (p["id"] == 0) | (r(p["id"]) == 0)
        jump = np.abs(p["z"] - r(p["z"])) > zstep
        fine = p["fine"] | r(p["fine"])                                     # cables and rays keep a light line
        sil |= diff & (bg | jump) & ~fine; obj |= diff & ~bg & ~fine; cre |= diff & fine
        cre |= ~diff & ~bg & (((p["n"] * r(p["n"])).sum(-1) < 0.86) | jump)
        sil |= p["glass"] != r(p["glass"])
    for m in (sil, obj, cre):
        m[-1] = m[:, -1] = False
    return sil, obj, cre


def day(s, size, p, ls, thumb=False):
    H, W = p["id"].shape
    sil, obj, cre = ls
    body, sh = p["id"] > 0, p["shade"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ink = np.zeros((H, W), np.float32)
    if thumb:                                                             # small: bold lines and flat tone, no hatching
        ink = np.maximum(ink, grow(cre, 5) * 0.55); ink = np.maximum(ink, grow(obj, 9) * 0.8); ink = np.maximum(ink, grow(sil, 15) * 1.0)
        tone = np.clip((0.8 - sh) * 0.95, 0, 0.72) * body + np.clip((np.median(sh[~body]) - 0.06 - sh) * 0.7, 0, 0.22) * ~body
    else:
        wob = 2.2 * np.sin(xx / 97 + yy / 61) + 1.4 * np.sin(yy / 37 - xx / 83)
        ang = np.radians(np.array([45, 45, 12, 62, -52, 45], np.float32))[np.where(body, p["code"], 0).clip(0, 5)]
        ang = np.where(body, ang, np.radians(12))
        def hatch(a, step, w):
            u = (xx * np.sin(a) + yy * np.cos(a) + wob) % step
            return np.clip(1 - np.abs(u - step / 2) / (w / 2) + 0.5, 0, 1)
        ink = np.maximum(ink, (sh < 0.6) * body * hatch(ang, 13, 1.8 + 3.4 * np.clip(0.6 - sh, 0, 0.35)) * 0.8)
        ink = np.maximum(ink, (sh < 0.33) * body * hatch(ang + np.radians(68), 13, 2.4) * 0.8)
        ink = np.maximum(ink, (sh < 0.14) * body * hatch(ang + np.radians(34), 8, 3.4) * 0.9)
        ink = np.maximum(ink, (sh < 0.8) * ~body * hatch(ang, 15, 2.0) * 0.5)
        ink = np.maximum(ink, grow(cre, 3) * 0.8); ink = np.maximum(ink, grow(obj, 3) * 0.95); ink = np.maximum(ink, grow(sil, 7) * 1.0)
        tone = np.clip((0.75 - sh) * 0.3, 0, 0.16) * body
    acc = p["acc"] & body
    col, a = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    def over(c, al):
        nonlocal col, a
        na = al + a * (1 - al); col = np.where(na[..., None] > 0, (c * al[..., None] + col * (a * (1 - al))[..., None]) / np.maximum(na, 1e-6)[..., None], col); a = na
    over(PAPER, body * 0.72); over(INK, tone); over(ACC, acc * (0.85 if thumb else 0.55 + 0.25 * np.clip(1 - sh, 0, 1))); over(INK, ink)
    im = Image.fromarray(np.dstack([col, a * 255]).round().clip(0, 255).astype(np.uint8), "RGBA").resize(size, Image.LANCZOS)
    im.save(OUT / (f"{s}-thumb.webp" if thumb else f"{s}-day.webp"), quality=82, method=6)


def night(s, tag, name):
    p = passes(s, tag); H, W = p["id"].shape
    sil, obj, cre = lines(p, 0.035)
    body = p["id"] > 0
    v = np.clip((p["shade"] - 0.14) * 1.25, 0, 1); v = np.where(p["acc"], np.maximum(v, 0.9), v)
    v = np.round(v * 4) / 4                                               # few, flat levels: a pattern per face, not noise
    on = body & (v > np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W])
    mean = np.asarray(Image.fromarray((v * body * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), np.float32) / 255
    ln = (obj | cre) & body
    on = np.where(ln, mean < 0.42, on)                                    # a dark line on a lit face, a lit line on a dark one
    on |= sil
    px = np.zeros((H, W, 4), np.uint8); px[on] = (*GREEN, 255)
    Image.fromarray(px, "RGBA").save(OUT / f"{s}-{name}.png", optimize=True)


def one(s):
    p = passes(s, "day"); ls = lines(p, 0.02)
    day(s, (900, 600), p, ls); day(s, (288, 192), p, ls, True); night(s, "night", "night"); night(s, "nthumb", "night-thumb")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or sorted({f.name[: -len("-day-id.png")] for f in SRC.glob("*-day-id.png")})
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(one, names))
    print(f"stylized {len(names)} icons")
