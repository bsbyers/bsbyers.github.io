"""Paper-mode background: a seamless pulp tile and two coffee-ring stains (run by hand; outputs are committed).

Writes public/assets/paper/pulp.webp (512 px tile: fibres, pulp specks, mottling) and ring-1.webp, ring-2.webp
(irregular rings, darker at the rim as dried coffee is). Everything is low alpha so text contrast stays AA.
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


def ring(n=560, seed=0, r0=0.36):
    g = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    cx, cy = n / 2 + g.normal(0, 6), n / 2 + g.normal(0, 6)
    th = np.arctan2(yy - cy, xx - cx)
    rr = np.hypot(xx - cx, yy - cy) / n
    wobble = sum(g.uniform(0.002, 0.008) * np.sin(k * th + g.uniform(0, 6.28)) for k in range(2, 9))
    R = r0 + wobble
    edge = np.exp(-((rr - R) / 0.006) ** 2)                      # the dark dried rim
    inner = np.clip((R - rr) / 0.05, 0, 1) * 0.18                 # faint tint inside
    gap = 0.55 + 0.45 * np.clip(np.sin(th * 1.3 + 1) + 0.6, 0, 1)  # the rim fades where the mug lifted unevenly
    a = (edge * 0.55 * gap + inner * (rr < R)) * 0.32
    noise = np.asarray(Image.fromarray((g.random((n, n)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    a *= 0.75 + 0.5 * noise
    rgba = np.zeros((n, n, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 122, 78, 38
    rgba[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pulp().save(OUT / "pulp.webp", "WEBP", quality=80, method=6)
    ring(seed=3).save(OUT / "ring-1.webp", "WEBP", quality=80, method=6)
    ring(seed=9, r0=0.33).rotate(40).save(OUT / "ring-2.webp", "WEBP", quality=80, method=6)
    print("paper: pulp tile and two rings")


if __name__ == "__main__":
    main()
