"""Derived graphics for writing and papers: a day plate (ink sketch) and a night plate (8-bit pixels).

Essays with images: the lead image of the essay (already self-hosted under public/assets/writing/<slug>/) is
  - day:   edge-traced into a slightly rough black-and-white ink drawing with a transparent ground (WebP),
  - night: downsampled to 128 px wide and dithered (4x4 Bayer) into the underlayer palette (PNG, shown pixelated).
Pieces without a usable figure (papers, external articles): a small notebook sketch of the central idea, drawn from
a few primitives per topic, written as SVG for the day and rasterized without anti-aliasing for the night.

Writes public/assets/plates/* and src/data/generated/plates.json. Deterministic: same inputs, same bytes.
"""
import json, math, pathlib, random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "src" / "data" / "generated"
OUT = ROOT / "public" / "assets" / "plates"
INK = (31, 28, 24)
# Underlayer palette (cyberpunk greens and reds), darkest to brightest, then the red accents.
GREENS = [(11, 14, 12), (18, 48, 32), (30, 107, 69), (57, 255, 136), (185, 255, 214)]
REDS = [(122, 26, 44), (255, 59, 92)]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def ink_sketch(src: Image.Image, width=640):
    im = ImageOps.exif_transpose(src).convert("RGB")
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    g = np.asarray(ImageOps.autocontrast(im.convert("L"), cutoff=1), dtype=np.float32) / 255.0
    if g.mean() < 0.4:  # dark ground: trace it as a light one, or the dodge turns the ground into grey noise
        g = 1 - g
    # pencil: colour-dodge of the grey by its blurred inverse
    inv_blur = np.asarray(Image.fromarray(((1 - g) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), dtype=np.float32) / 255.0
    dodge = np.clip(g / np.maximum(1e-3, 1 - inv_blur), 0, 1)
    pencil = 1 - dodge
    # contour lines from a lightly blurred grey
    gb = Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(gb, dtype=np.float32) / 255.0
    gx = np.zeros_like(a); gy = np.zeros_like(a)
    gx[:, 1:-1] = a[:, 2:] - a[:, :-2]
    gy[1:-1, :] = a[2:, :] - a[:-2, :]
    edges = np.hypot(gx, gy)
    edges = np.clip(edges / (np.percentile(edges, 97) + 1e-6), 0, 1)
    dark = np.maximum(pencil * 1.4, edges * 0.95)
    # roughness: a fixed fibre noise breaks up the strokes, and a one-pixel wobble shifts rows
    rng = np.random.default_rng(7)
    noise = np.asarray(Image.fromarray((rng.random(dark.shape) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0
    dark = np.clip((dark - 0.2) * 1.7, 0, 1) * (0.75 + 0.5 * noise)
    wob = np.round(np.sin(np.arange(dark.shape[0]) / 9.0) * 0.8).astype(int)
    dark = np.stack([np.roll(r, s) for r, s in zip(dark, wob)])
    dark[dark < 0.12] = 0  # clean ground; small specks cost bytes and read as dirt
    alpha = (np.round(np.clip(dark, 0, 1) * 5) / 5 * 235).astype(np.uint8)  # six ink densities, like a pen, not a photo
    rgba = np.zeros((*alpha.shape, 4), dtype=np.uint8)
    rgba[..., :3] = INK
    rgba[..., 3] = alpha
    return Image.fromarray(rgba, "RGBA")


def pixel_plate(src: Image.Image, width=128):
    im = ImageOps.exif_transpose(src).convert("RGB")
    h = max(1, round(im.height * width / im.width))
    im = ImageOps.autocontrast(im.resize((width, h), Image.BOX), cutoff=2)
    rgb = np.asarray(im, dtype=np.float32)
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
    red = (rgb[..., 0] > rgb[..., 1] + 45) & (rgb[..., 0] > rgb[..., 2] + 45)
    th = np.tile(BAYER, (h // 4 + 1, width // 4 + 1))[:h, :width]
    out = np.zeros((h, width, 3), dtype=np.uint8)
    lv = lum * (len(GREENS) - 1)
    idx = np.clip(np.floor(lv + th), 0, len(GREENS) - 1).astype(int)
    pal = np.array(GREENS, dtype=np.uint8)
    out[:] = pal[idx]
    ridx = np.clip(np.floor(lum * (len(REDS) - 1) + th), 0, len(REDS) - 1).astype(int)
    if red.mean() < 0.25:  # red is an accent; a mostly red image stays green
        out[red] = np.array(REDS, dtype=np.uint8)[ridx][red]
    return Image.fromarray(out, "RGB")


# ---- notebook sketches -------------------------------------------------------------------------------------
# Each sketch is a list of primitives in a 400 x 260 box: ("line", [(x, y), ...]), ("circle", cx, cy, r),
# ("rect", x, y, w, h), ("text", x, y, "label"). Day: jittered SVG strokes. Night: the same shapes, no anti-aliasing.

def qr(x, y, s):
    cells = [(0, 0), (2, 0), (1, 1), (3, 1), (0, 2), (2, 2), (3, 3), (1, 3)]
    return [("rect", x, y, s, s)] + [("fill", x + 3 + cx * (s - 6) / 4, y + 3 + cy * (s - 6) / 4, (s - 6) / 4) for cx, cy in cells]


SKETCHES = {
    "passports": {"idea": "a reclaimed beam carries an engraved code that points to its passport",
                  "p": [("rect", 30, 150, 210, 34), ("line", [(30, 167), (240, 167)]), *qr(170, 154, 26),
                        ("line", [(196, 160), (250, 110), (290, 80)]), ("rect", 290, 40, 82, 104),
                        ("line", [(302, 62), (360, 62)]), ("line", [(302, 80), (352, 80)]), ("line", [(302, 98), (360, 98)]),
                        ("line", [(302, 116), (340, 116)]), ("text", 296, 160, "passport"), ("text", 40, 210, "reused beam")]},
    "decentral": {"idea": "a mesh with no centre; one node is a thing with its own identifier",
                  "p": [("circle", 80, 70, 12), ("circle", 200, 40, 12), ("circle", 320, 80, 12), ("circle", 110, 190, 12),
                        ("circle", 250, 200, 12), ("rect", 176, 108, 46, 46),
                        ("line", [(80, 70), (200, 40), (320, 80), (250, 200), (110, 190), (80, 70)]),
                        ("line", [(80, 70), (176, 130)]), ("line", [(320, 80), (222, 130)]), ("line", [(200, 40), (199, 108)]),
                        ("line", [(110, 190), (176, 150)]), ("line", [(250, 200), (210, 154)]), ("text", 160, 245, "did:thing")]},
    "reuse": {"idea": "a building component loops back into a new building instead of out as waste",
              "p": [("rect", 175, 95, 50, 70), ("line", [(150, 60), (200, 30), (250, 60)]),
                    ("arc", 200, 128, 100, 200, 520), ("line", [(298, 118), (302, 134), (314, 122)]),
                    ("text", 120, 254, "take apart, keep, use again")]},
    "materials": {"idea": "rare earths recovered from secondary feedstocks",
                  "p": [("rect", 40, 60, 90, 100), ("text", 62, 118, "REE"), ("line", [(130, 110), (210, 110)]),
                        ("line", [(200, 100), (212, 110), (200, 120)]),
                        ("line", [(230, 170), (260, 70), (300, 50), (340, 90), (330, 170), (230, 170)]),
                        ("line", [(260, 70), (290, 110), (300, 50)]), ("line", [(290, 110), (330, 170)]),
                        ("text", 230, 215, "from scrap, not mines")]},
    "education": {"idea": "a building explored through a headset",
                  "p": [("rect", 120, 70, 160, 80), ("circle", 165, 110, 22), ("circle", 235, 110, 22),
                        ("line", [(120, 100), (70, 90)]), ("line", [(280, 100), (330, 90)]),
                        ("line", [(170, 210), (200, 180), (230, 210), (230, 240), (170, 240), (170, 210)]),
                        ("text", 120, 40, "see the building")]},
    "policy": {"idea": "rules weighed against what they are meant to protect",
               "p": [("line", [(200, 40), (200, 220)]), ("line", [(110, 70), (290, 70)]), ("line", [(150, 230), (250, 230)]),
                     ("line", [(110, 70), (85, 140), (135, 140), (110, 70)]), ("line", [(290, 70), (265, 140), (315, 140), (290, 70)]),
                     ("text", 60, 170, "review"), ("text", 255, 170, "trust")]},
    "wellbeing": {"idea": "the room shapes the people in it",
                  "p": [("line", [(80, 120), (200, 50), (320, 120)]), ("rect", 100, 120, 200, 110), ("rect", 140, 150, 50, 40),
                        ("circle", 250, 165, 10), ("line", [(250, 175), (250, 205)]), ("line", [(250, 205), (240, 225)]),
                        ("line", [(250, 205), (260, 225)]), ("circle", 340, 50, 18)]},
    "ai": {"idea": "a model looking for cracks in a bridge",
           "p": [("line", [(30, 180), (370, 180)]), ("arc", 200, 260, 140, 200, 340), ("line", [(90, 180), (90, 230)]),
                 ("line", [(310, 180), (310, 230)]), ("circle", 250, 90, 40), ("line", [(278, 118), (330, 160)]),
                 ("line", [(240, 80), (248, 92), (244, 100), (256, 110)])]},
    "innovation": {"idea": "a pump station with its cable to the open internet cut",
                   "p": [("circle", 90, 140, 40), ("line", [(130, 140), (190, 140)]), ("rect", 60, 190, 60, 30),
                         ("line", [(90, 100), (90, 70), (150, 70)]), ("circle", 320, 90, 42),
                         ("line", [(278, 90), (362, 90)]), ("arc", 320, 90, 42, 260, 280), ("line", [(320, 48), (320, 132)]),
                         ("line", [(190, 140), (230, 120)]), ("line", [(248, 110), (278, 95)]),
                         ("line", [(226, 104), (252, 128)]), ("line", [(232, 128), (248, 102)]),
                         ("text", 40, 248, "local control, no inbound ports")]},
}


def jitter(points, rng, amp=1.6, step=14):
    out = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / step))
        for i in range(n):
            t = i / n
            out.append((x1 + (x2 - x1) * t + rng.uniform(-amp, amp), y1 + (y2 - y1) * t + rng.uniform(-amp, amp)))
    out.append((points[-1][0] + rng.uniform(-amp, amp), points[-1][1] + rng.uniform(-amp, amp)))
    return out


def shape_points(p):
    k = p[0]
    if k == "line":
        return p[1]
    if k == "rect":
        _, x, y, w, h = p
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    if k == "circle":
        _, cx, cy, r = p
        return [(cx + r * math.cos(a / 16 * math.pi), cy + r * math.sin(a / 16 * math.pi)) for a in range(33)]
    if k == "arc":
        _, cx, cy, r, a0, a1 = p
        n = max(8, int((a1 - a0) / 8))
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return None


def sketch_svg(key):
    rng = random.Random(key)
    parts = []
    for p in SKETCHES[key]["p"]:
        if p[0] == "text":
            parts.append(f'<text x="{p[1]}" y="{p[2]}">{p[3]}</text>')
            continue
        if p[0] == "fill":
            _, x, y, s = p
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" class="f"/>')
            continue
        pts = shape_points(p)
        for pass_ in range(2):  # two passes, like a pen going over a line twice
            d = jitter(pts, rng, amp=1.4 + pass_ * 0.6)
            parts.append('<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in d) + f'" class="s{pass_}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 260" width="400" height="260">'
            '<style>path{fill:none;stroke:#1f1c18;stroke-linecap:round;stroke-linejoin:round}.s0{stroke-width:1.6}'
            '.s1{stroke-width:.8;opacity:.55}.f{fill:#1f1c18}text{font:italic 15px Georgia,serif;fill:#1f1c18}</style>'
            + "".join(parts) + "</svg>\n")


def sketch_night(key, scale=0.32):
    w, h = round(400 * scale), round(260 * scale)
    im = Image.new("RGB", (w, h), GREENS[0])
    dr = ImageDraw.Draw(im)
    for p in SKETCHES[key]["p"]:
        if p[0] == "text":
            continue
        if p[0] == "fill":
            _, x, y, s = p
            dr.rectangle([x * scale, y * scale, (x + s) * scale, (y + s) * scale], fill=GREENS[3])
            continue
        pts = [(x * scale, y * scale) for x, y in shape_points(p)]
        dr.line(pts, fill=GREENS[3], width=1)
    # a dim echo one pixel down and right, like phosphor bleed
    arr = np.asarray(im).copy()
    lit = (arr == np.array(GREENS[3], dtype=np.uint8)).all(-1)
    echo = np.roll(np.roll(lit, 1, 0), 1, 1) & ~lit
    arr[echo] = GREENS[1]
    return Image.fromarray(arr)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    writing = json.loads((GEN / "writing.json").read_text())
    papers = json.loads((GEN / "papers.json").read_text())["papers"]
    plates = {}
    for s in writing["series"]:
        imgs = list((s.get("images") or {}).items())
        if not imgs:
            continue
        orig, local = imgs[0]
        src = Image.open(ROOT / "public" / local.lstrip("/"))
        day = ink_sketch(src)
        night = pixel_plate(src)
        day.save(OUT / f"{s['slug']}-day.webp", "WEBP", quality=60, method=6)
        day.resize((160, round(day.height * 160 / day.width)), Image.LANCZOS).save(OUT / f"{s['slug']}-thumb.webp", "WEBP", quality=70, method=6)
        night.save(OUT / f"{s['slug']}-night.png", optimize=True)
        host = orig.split("/")[2].replace("cdn-images-1.medium.com", "Medium").replace("media.licdn.com", "LinkedIn").replace("zurichinstitute.org", "the Zurich Institute")
        plates[s["slug"]] = {"kind": "figure", "day": f"/assets/plates/{s['slug']}-day.webp", "night": f"/assets/plates/{s['slug']}-night.png",
                             "thumb": f"/assets/plates/{s['slug']}-thumb.webp", "w": day.width, "h": day.height,
                             "alt": "Ink drawing traced from the essay's lead image.",
                             "credit": f"Traced from the essay's lead image, as first published on {host}; see the essay for its source."}
    for key in SKETCHES:
        (OUT / f"sketch-{key}.svg").write_text(sketch_svg(key))
        sketch_night(key).save(OUT / f"sketch-{key}-night.png", optimize=True)
    def sketch_entry(key):
        return {"kind": "sketch", "day": f"/assets/plates/sketch-{key}.svg", "thumb": f"/assets/plates/sketch-{key}.svg", "night": f"/assets/plates/sketch-{key}-night.png",
                "w": 400, "h": 260, "alt": f"Notebook sketch: {SKETCHES[key]['idea']}.",
                "credit": "A notebook sketch of the central idea, drawn for this site; not a figure from the publication."}
    for e in writing["external"]:
        if e.get("slug"):
            plates[e["slug"]] = sketch_entry(e.get("thread") or "innovation")
    for p in papers:
        plates[f"paper:{p['id']}"] = sketch_entry(p["topics"][0] if p["topics"] else "reuse")
    (GEN / "plates.json").write_text(json.dumps(plates, ensure_ascii=False, indent=1))
    print(f"plates: {sum(1 for v in plates.values() if v['kind'] == 'figure')} traced figures, {len(SKETCHES)} sketches for "
          f"{sum(1 for v in plates.values() if v['kind'] == 'sketch')} items")


if __name__ == "__main__":
    main()
