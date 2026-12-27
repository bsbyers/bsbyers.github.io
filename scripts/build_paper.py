"""Paper-mode background: a seamless pulp tile and a coffee-ring stain (run by hand; outputs are committed).

Writes public/assets/paper/pulp.webp (512 px tile: fibres, pulp specks, mottling) and ring.webp
(a mug base, darker at the rim as dried coffee is). Everything is low alpha so text contrast stays AA.
"""
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "assets" / "paper"
rng = np.random.default_rng(1813)


def seamless_blur(a, r):
    t = np.tile((a * 255).astype(np.uint8), (3, 3))
    b = np.asarray(Image.fromarray(t, "L").filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    n = a.shape[0]
    return b[n : 2 * n, n : 2 * n]


def pulp(n=512):
    alpha = np.zeros((n, n), np.float32)
    shade = np.zeros((n, n), np.float32)   # 0 = brown fibre, 1 = pale pulp fleck
    # mottling: soft clouds of slightly darker pulp
    m = seamless_blur(rng.random((n, n)).astype(np.float32), 22)
    m = (m - m.min()) / (m.max() - m.min())
    alpha += np.clip(m - 0.45, 0, 1) * 0.10
    # fibres: short curved strokes, drawn on a wrapped canvas
    img = Image.new("L", (n * 3, n * 3), 0)
    d = ImageDraw.Draw(img)
    for _ in range(1400):
        x, y = rng.uniform(0, 3 * n, 2)
        ang = rng.uniform(0, np.pi)
        L = rng.uniform(4, 14)
        pts = []
        for s in np.linspace(0, 1, 6):
            ang += rng.normal(0, 0.25)
            pts.append((x + np.cos(ang) * L * s, y + np.sin(ang) * L * s))
        d.line(pts, fill=int(rng.uniform(40, 120)), width=1)
    big = np.asarray(img, np.float32) / 255
    f = np.max([big[i * n : (i + 1) * n, j * n : (j + 1) * n] for i in range(3) for j in range(3)], axis=0)  # fold: seamless
    alpha = np.maximum(alpha, f * 0.08)
    # specks: tiny dark inclusions and pale flecks
    for _ in range(260):
        x, y = rng.integers(0, n, 2)
        alpha[y, x] = max(alpha[y, x], rng.uniform(0.15, 0.35))
    pale = rng.random((n, n)) < 0.002
    shade[pale] = 1
    alpha[pale] = 0.35
    rgba = np.zeros((n, n, 4), np.uint8)
    rgba[..., 0] = np.where(shade > 0, 255, 120)
    rgba[..., 1] = np.where(shade > 0, 252, 92)
    rgba[..., 2] = np.where(shade > 0, 240, 52)
    rgba[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def ring(n=720, seed=4):
    """A mug base: a true circle, a dark dried rim on both sides of a pale band, broken where the base sat dry,
    a fainter second print where the mug was put down again, and a few drips."""
    g = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    def noise1(th, ks):                                              # smooth noise around the circle
        return sum(g.uniform(0.4, 1) / k ** 0.6 * np.sin(k * th + g.uniform(0, 6.28)) for k in ks)
    grain = np.asarray(Image.fromarray((g.random((n, n)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    grain = np.clip((grain - 0.5) * 5 + 0.5, 0, 1)
    def base(cx, cy, R, k, dry):
        th, r = np.arctan2(yy - cy, xx - cx), np.hypot(xx - cx, yy - cy)
        jag = 0.9 * noise1(th, range(9, 40, 5))                       # the rim is a circle; only its edge is ragged
        w = 15 + 4 * noise1(th, (2, 3, 5))
        wet = np.clip(0.62 + 0.5 * noise1(th, (1, 2, 3)) - dry, 0, 1)
        outer = np.exp(-(((r - R - jag) / 2.1) ** 2)) + 0.35 * np.exp(-(((r - R + 3) / 4.5) ** 2))
        inner = np.exp(-(((r - (R - w) - jag * 0.7) / 1.5) ** 2)) * 0.6
        band = ((r < R) & (r > R - w)) * 0.24
        return (outer + inner + band) * wet * k
    a = base(330, 370, 262, 0.62, 0.0)
    a = np.maximum(a, base(372, 344, 262, 0.30, 0.35))
    for x, y, s in ((628, 132, 9), (655, 168, 4), (611, 96, 3), (82, 640, 5)):
        d = np.hypot(xx - x, yy - y); a = np.maximum(a, (np.exp(-(((d - s) / 1.3) ** 2)) * 0.5 + (d < s) * 0.2) * 0.8)
    a *= 0.72 + 0.4 * grain
    rgba = np.zeros((n, n, 4), np.uint8); rgba[..., 0], rgba[..., 1], rgba[..., 2] = 112, 66, 28
    rgba[..., 3] = (np.clip(a, 0, 0.7) * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pulp().save(OUT / "pulp.webp", "WEBP", quality=80, method=6)
    ring().save(OUT / "ring.webp", "WEBP", quality=86, method=6)
    print("paper: pulp tile and one coffee ring")


if __name__ == "__main__":
    main()
