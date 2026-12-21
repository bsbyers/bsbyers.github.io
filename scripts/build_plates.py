"""Plates for writing and papers: a drawn sketch of each piece's idea, in two renderings.

Day:   ink on paper, as SVG: jittered double strokes, hatching for solid parts, a few handwritten labels.
Night: 8-bit pixel art, as PNG: the same shapes filled from a 16-colour palette at 128 x 83 pixels with
       dark outlines, shown pixelated.

Each essay and article has its own sketch; papers share one per topic. No photographs are traced and no
image from a post is reused, so nothing here is a copy of someone else's figure or of an AI-generated image.
Writes public/assets/plates/* and src/data/generated/plates.json. Deterministic.
"""
import json, math, pathlib, random

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "src" / "data" / "generated"
OUT = ROOT / "public" / "assets" / "plates"
W, H = 400, 260
INK = "#1f1c18"
# a 16-colour 8-bit palette
PAL = {"night": "#1d2b53", "plum": "#7e2553", "forest": "#008751", "wood": "#ab5236", "stone": "#5f574f", "metal": "#c2c3c7",
       "paper": "#fff1e8", "red": "#ff004d", "orange": "#ffa300", "yellow": "#ffec27", "green": "#00e436", "sky": "#29adff",
       "lav": "#83769c", "pink": "#ff77a8", "peach": "#ffccaa", "black": "#000000"}
HATCH = {"wood", "stone", "metal", "plum", "forest", "night", "black", "lav"}   # solid parts are hatched by day
WASH = {"red": "#b23a2a", "orange": "#b8742a", "yellow": "#b39a2a", "green": "#2f6b3c", "sky": "#24386b", "pink": "#9a4f6f"}


# ---- shapes ------------------------------------------------------------------------------------------------
def R(x, y, w, h, fill=None): return ("poly", [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill)
def P(pts, fill=None): return ("poly", pts, fill)
def C(cx, cy, r, fill=None): return ("circle", (cx, cy, r), fill)
def E(cx, cy, rx, ry, fill=None): return ("ellipse", (cx, cy, rx, ry), fill)
def L(pts, col="black", w=2): return ("line", pts, col, w)
def A(cx, cy, r, a0, a1, col="black", w=2): return ("line", [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)], col, w)
def T(x, y, s): return ("text", (x, y), s)
def arrow(x1, y1, x2, y2, col="black"):
    a = math.atan2(y2 - y1, x2 - x1)
    return [L([(x1, y1), (x2, y2)], col), L([(x2 - 10 * math.cos(a - 0.5), y2 - 10 * math.sin(a - 0.5)), (x2, y2), (x2 - 10 * math.cos(a + 0.5), y2 - 10 * math.sin(a + 0.5))], col)]
def qr(x, y, s, fill="black"):
    out = [R(x, y, s, s, "paper")]
    for cx, cy in [(0, 0), (2, 0), (1, 1), (3, 1), (0, 2), (2, 2), (3, 3), (1, 3), (3, 0)]:
        out.append(R(x + 2 + cx * (s - 4) / 4, y + 2 + cy * (s - 4) / 4, (s - 4) / 4, (s - 4) / 4, fill))
    return out
def house(x, y, w, h, wall="paper", roof="red"):
    return [R(x, y, w, h, wall), P([(x - 6, y), (x + w / 2, y - h * 0.55), (x + w + 6, y)], roof), R(x + w * 0.4, y + h * 0.45, w * 0.22, h * 0.55, "wood")]


SK = {}
# --- essays and articles: one sketch each --------------------------------------------------------------------
SK["when-scarcity-inverts"] = ("sky", "an hourglass turned over: ideas and goods pour freely, and the scarce thing is the choosing", [
    R(0, 220, 400, 40, "stone"),
    P([(130, 30), (270, 30), (210, 130), (270, 230), (130, 230), (190, 130)], "paper"), R(120, 22, 160, 10, "wood"), R(120, 228, 160, 10, "wood"),
    P([(150, 222), (250, 222), (200, 160)], "yellow"), P([(160, 40), (240, 40), (204, 98), (196, 98)], "yellow"),
    L([(200, 130), (200, 160)], "orange", 2),
    C(318, 70, 16, "yellow"), L([(312, 86), (324, 86)], "metal", 3), L([(314, 92), (322, 92)], "metal", 3),
    C(78, 120, 14, "peach"), L([(78, 134), (78, 180)], "black"), L([(78, 150), (104, 136)], "black"), L([(78, 150), (56, 160)], "black"),
    T(286, 120, "ideas"), T(32, 206, "choice")])
SK["the-rise-of-the-slopitect"] = ("night", "a drafting triangle beside a row of identical houses, the last one melting", [
    R(0, 220, 400, 40, "stone"),
    *house(40, 150, 60, 70), *house(130, 150, 60, 70), *house(220, 150, 60, 70, roof="pink"),
    P([(305, 150), (365, 150), (368, 190), (352, 186), (350, 214), (336, 196), (322, 220), (318, 190), (302, 196)], "paper"),
    P([(300, 150), (335, 112), (370, 150)], "pink"),
    P([(40, 40), (40, 110), (110, 110)], "metal"), L([(52, 62), (52, 98), (88, 98), (52, 62)], "black", 1),
    T(240, 60, "generate, generate")])
SK["circular-economy-is-about-mitigating-entropy"] = ("sky", "an ordered stack of blocks, the same blocks scattered, and an arrow that brings them back", [
    R(0, 222, 400, 38, "stone"),
    *[R(30 + c * 26, 196 - r * 26, 24, 24, ["wood", "orange", "yellow"][(r + c) % 3]) for r in range(4) for c in range(3)],
    *[R(x, y, 22, 22, f) for (x, y), f in zip([(250, 200), (282, 190), (318, 204), (350, 196), (266, 172), (330, 170), (300, 160)], ["wood", "orange", "yellow", "wood", "orange", "yellow", "wood"])],
    *arrow(120, 120, 240, 150), A(200, 150, 120, 200, 340, "green", 3),
    L([(310, 72), (318, 90), (300, 86)], "green", 3),
    T(36, 70, "order"), T(270, 248, "entropy")])
SK["future-of-living-decentralized-sustainability"] = ("sky", "houses in a ring, trading with each other directly, a leaf at the centre", [
    *[x for a in range(6) for x in house(200 + 130 * math.cos(math.radians(a * 60 + 30)) - 20, 130 + 85 * math.sin(math.radians(a * 60 + 30)) - 10, 40, 36, roof=["red", "orange", "green"][a % 3])],
    *[L([(200 + 115 * math.cos(math.radians(a * 60 + 30)), 135 + 75 * math.sin(math.radians(a * 60 + 30))), (200 + 115 * math.cos(math.radians(a * 60 + 90)), 135 + 75 * math.sin(math.radians(a * 60 + 90)))], "yellow", 2) for a in range(6)],
    E(200, 132, 26, 16, "green"), L([(178, 140), (222, 124)], "forest", 2),
    T(160, 250, "peer to peer")])
SK["what-if-we-let-our-buildings-become-ubiquitous-computers"] = ("night", "an office block drawn as a microchip, its windows as cells and its edges as pins", [
    R(110, 40, 180, 190, "stone"), R(126, 56, 148, 158, "lav"),
    *[R(138 + c * 34, 68 + r * 34, 24, 22, "sky" if (r * 4 + c) % 3 else "yellow") for r in range(4) for c in range(4)],
    *[L([(110, 60 + i * 24), (88, 60 + i * 24)], "metal", 3) for i in range(7)],
    *[L([(290, 60 + i * 24), (312, 60 + i * 24)], "metal", 3) for i in range(7)],
    R(186, 196, 28, 34, "wood"), T(316, 40, "sense"), T(20, 40, "compute")])
SK["green-triangle-greenwashing-and-goodharts-law"] = ("paper", "a triangle of carbon, time and cost, and a gauge whose needle is being pushed by hand", [
    P([(90, 210), (190, 40), (290, 210)], "green"), P([(140, 180), (190, 96), (240, 180)], "paper"),
    T(166, 34, "carbon"), T(40, 232, "time"), T(288, 232, "cost"),
    A(330, 110, 44, 180, 360, "black", 3), L([(330, 110), (356, 80)], "red", 3), C(330, 110, 5, "black"),
    C(364, 72, 8, "peach"), T(296, 136, "the measure")])
SK["on-the-aesthetics-of-reuse"] = ("sky", "a dome built from reclaimed timber, every strut a different length and colour", [
    R(0, 220, 400, 40, "forest"),
    A(200, 220, 130, 180, 360, "wood", 5), A(200, 220, 90, 180, 360, "wood", 4), A(200, 220, 50, 180, 360, "wood", 4),
    *[L([(200 + 130 * math.cos(math.radians(a)), 220 + 130 * math.sin(math.radians(a))), (200 + 50 * math.cos(math.radians(a + 18)), 220 + 50 * math.sin(math.radians(a + 18)))], ["wood", "orange", "stone"][i % 3], 4) for i, a in enumerate(range(180, 361, 30))],
    E(200, 222, 120, 8, "stone"), T(20, 40, "nothing new")])
SK["buckminster-fuller-and-the-circular-economy"] = ("night", "a geodesic globe: Spaceship Earth, a closed system with nothing thrown away", [
    C(200, 130, 100, "sky"), *[E(200, 130, 100 * k, 100, None) for k in (0.35, 0.7)], *[L([(100 + 4, 130 + d), (300 - 4, 130 + d)], "paper", 1) for d in (-60, 0, 60)],
    P([(150, 90), (190, 70), (220, 100), (180, 120)], "green"), P([(220, 150), (260, 140), (250, 190), (226, 180)], "green"),
    *[L([(200 + 100 * math.cos(math.radians(a)), 130 + 100 * math.sin(math.radians(a))), (200 + 100 * math.cos(math.radians(a + 72)), 130 + 100 * math.sin(math.radians(a + 72)))], "metal", 2) for a in range(-90, 270, 72)],
    T(300, 40, "spaceship earth")])
SK["get-your-operational-technology-off-the-internet"] = ("sky", "a water tower and pump house with a locked control box, its cable to the internet cut", [
    R(0, 222, 400, 38, "stone"),
    R(40, 60, 70, 60, "metal"), L([(50, 120), (44, 222)], "black", 3), L([(100, 120), (106, 222)], "black", 3), L([(48, 170), (102, 170)], "black", 2),
    *house(140, 160, 70, 62, roof="stone"), L([(110, 200), (140, 200)], "sky", 5),
    R(230, 150, 40, 50, "night"), R(238, 160, 24, 10, "green"), P([(240, 136), (260, 136), (260, 150), (240, 150)], "yellow"), A(250, 136, 8, 180, 360, "metal", 3),
    L([(270, 170), (300, 150)], "black", 2), L([(316, 138), (340, 120)], "black", 2), L([(298, 132), (318, 156)], "red", 3), L([(298, 156), (318, 132)], "red", 3),
    E(352, 92, 36, 22, "paper"), E(332, 100, 22, 16, "paper"), T(318, 60, "internet")])
SK["x:academic"] = ("paper", "a reclaimed beam with a code on it, read by a phone", [
    R(30, 150, 250, 40, "wood"), L([(30, 170), (280, 170)], "stone", 1), *qr(200, 154, 32),
    R(300, 60, 60, 110, "night"), R(306, 70, 48, 84, "sky"), *qr(314, 92, 30), L([(300, 120), (232, 160)], "red", 1),
    T(40, 224, "the information gap")])
SK["x:mitspr"] = ("paper", "a manuscript in a pickle jar", [
    R(130, 40, 140, 26, "metal"), P([(124, 66), (276, 66), (286, 100), (286, 220), (114, 220), (114, 100)], "sky"),
    R(150, 100, 70, 96, "paper"), *[L([(158, 112 + 12 * i), (210, 112 + 12 * i)], "stone", 1) for i in range(7)],
    E(240, 170, 16, 34, "green"), E(176, 196, 34, 10, "green"), T(296, 120, "review")])
SK["x:holcim"] = ("sky", "a building taken apart, its parts carried to a new one instead of the crusher", [
    R(0, 222, 400, 38, "stone"),
    R(30, 120, 80, 102, "paper"), *[R(40 + c * 34, 132 + r * 30, 24, 20, "sky") for r in range(3) for c in range(2)],
    *arrow(120, 150, 270, 150, "green"), R(160, 128, 40, 14, "wood"), R(206, 160, 28, 14, "sky"),
    R(290, 120, 80, 102, "paper"), *[R(300 + c * 34, 132 + r * 30, 24, 20, "sky") for r in range(3) for c in range(2)],
    P([(150, 222), (190, 190), (230, 222)], "stone"), L([(170, 186), (210, 214)], "red", 3), L([(170, 214), (210, 186)], "red", 3),
    T(140, 112, "reuse")])
# --- papers: one sketch per topic --------------------------------------------------------------------------
SK["passports"] = ("paper", "a reclaimed beam with an engraved code that points to its digital passport", [
    R(30, 160, 230, 36, "wood"), *qr(186, 162, 30), L([(216, 166), (282, 110)], "red", 1),
    R(282, 40, 88, 116, "sky"), R(292, 52, 68, 30, "paper"), *[L([(294, 96 + 12 * i), (356, 96 + 12 * i)], "paper", 1) for i in range(4)],
    T(286, 180, "passport")])
SK["decentral"] = ("night", "a mesh with no centre; one node is a building component with its own identifier", [
    *[C(x, y, 12, f) for x, y, f in [(70, 60, "sky"), (200, 36, "pink"), (330, 70, "sky"), (90, 200, "yellow"), (310, 200, "sky")]],
    *[L([a, b], "metal", 2) for a, b in [((70, 60), (200, 36)), ((200, 36), (330, 70)), ((330, 70), (310, 200)), ((310, 200), (90, 200)), ((90, 200), (70, 60)), ((70, 60), (176, 120)), ((330, 70), (224, 120)), ((90, 200), (176, 150)), ((310, 200), (224, 150))]],
    R(176, 108, 48, 48, "wood"), *qr(186, 118, 28), T(156, 244, "did:thing")])
SK["reuse"] = ("sky", "an old building taken apart and its parts built into a new one", SK["x:holcim"][2])
SK["materials"] = ("night", "rare earths recovered from scrap: a magnet, a crucible, and the element tile", [
    R(30, 40, 90, 100, "paper"), T(44, 100, "Nd"), T(40, 130, "60"),
    P([(170, 80), (260, 80), (250, 180), (180, 180)], "metal"), E(215, 84, 45, 10, "orange"),
    P([(290, 110), (370, 110), (370, 140), (290, 140)], "red"), P([(290, 140), (370, 140), (370, 170), (290, 170)], "sky"),
    *arrow(130, 140, 166, 140, "yellow"), *arrow(264, 140, 286, 140, "yellow"), R(0, 210, 400, 50, "stone"),
    *[R(x, 196, 16, 14, "metal") for x in (40, 70, 100)], T(30, 250, "from scrap, not mines")])
SK["education"] = ("lav", "students taking a building component apart through a headset", [
    R(110, 60, 180, 70, "night"), C(160, 95, 24, "sky"), C(240, 95, 24, "sky"), L([(110, 90), (70, 80)], "black", 3), L([(290, 90), (330, 80)], "black", 3),
    R(150, 170, 100, 30, "wood"), L([(190, 170), (190, 200)], "black", 1), *arrow(255, 185, 300, 185, "yellow"), R(304, 172, 40, 26, "wood"), T(140, 240, "take it apart")])
SK["policy"] = ("paper", "rules weighed against what they are meant to protect", [
    L([(200, 40), (200, 220)], "black", 3), L([(110, 70), (290, 70)], "black", 3), R(150, 220, 100, 12, "wood"),
    P([(80, 140), (140, 140), (110, 70)], "sky"), P([(260, 140), (320, 140), (290, 70)], "sky"),
    R(92, 116, 36, 22, "paper"), C(290, 126, 12, "yellow"), T(70, 170, "review"), T(266, 170, "trust")])
SK["wellbeing"] = ("sky", "a room with a window and a person in it; the room shapes the person", [
    R(60, 110, 280, 120, "paper"), P([(50, 110), (200, 40), (350, 110)], "red"), R(90, 140, 70, 56, "sky"), L([(125, 140), (125, 196)], "paper", 2),
    C(250, 160, 10, "peach"), L([(250, 170), (250, 200)], "black", 3), L([(250, 200), (240, 226)], "black", 3), L([(250, 200), (260, 226)], "black", 3),
    C(350, 46, 18, "yellow")])
SK["ai"] = ("sky", "a model looking for cracks in a bridge", [
    R(0, 200, 400, 60, "sky"), R(20, 150, 360, 16, "stone"), A(200, 260, 150, 205, 335, "stone", 5),
    R(80, 166, 12, 50, "stone"), R(308, 166, 12, 50, "stone"), L([(230, 152), (238, 160), (234, 166)], "red", 2),
    R(200, 120, 60, 42, None), L([(200, 120), (220, 120)], "yellow", 3), L([(260, 162), (240, 162)], "yellow", 3), C(290, 60, 18, "night"), C(290, 60, 8, "sky"),
    L([(276, 72), (240, 120)], "yellow", 1)])
SK["innovation"] = SK["get-your-operational-technology-off-the-internet"]


# ---- day: ink SVG -------------------------------------------------------------------------------------------
def jitter(pts, rng, amp=1.3, step=12):
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / step))
        for i in range(n):
            t = i / n
            out.append((x1 + (x2 - x1) * t + rng.uniform(-amp, amp), y1 + (y2 - y1) * t + rng.uniform(-amp, amp)))
    out.append((pts[-1][0] + rng.uniform(-amp, amp), pts[-1][1] + rng.uniform(-amp, amp)))
    return out


def outline(shape):
    k, g = shape[0], shape[1]
    if k == "poly":
        return list(g) + [g[0]]
    if k == "circle":
        cx, cy, r = g
        return [(cx + r * math.cos(a / 20 * math.pi), cy + r * math.sin(a / 20 * math.pi)) for a in range(41)]
    if k == "ellipse":
        cx, cy, rx, ry = g
        return [(cx + rx * math.cos(a / 20 * math.pi), cy + ry * math.sin(a / 20 * math.pi)) for a in range(41)]
    return list(g)


def svg(key, bg, shapes):
    rng = random.Random(key)
    d = lambda pts: "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    parts = []
    for s in shapes:
        if s[0] == "text":
            parts.append(f'<text x="{s[1][0]}" y="{s[1][1]}">{s[2]}</text>')
            continue
        pts = outline(s)
        if s[0] != "line":
            fill = s[2]
            if fill in HATCH:
                parts.append(f'<path d="{d(pts)}Z" fill="url(#h)"/>')
            elif fill in WASH:
                parts.append(f'<path d="{d(pts)}Z" fill="{WASH[fill]}" fill-opacity=".16"/>')
            elif fill:
                parts.append(f'<path d="{d(pts)}Z" fill="#fffaf0" fill-opacity=".5"/>')
            for p in range(2):
                parts.append(f'<path d="{d(jitter(pts, rng, 1.1 + 0.6 * p))}" class="s{p}"/>')
        else:
            w = s[3]
            col = WASH.get(s[2], INK)
            parts.append(f'<path d="{d(jitter(pts, rng, 0.9))}" class="s0" stroke="{col}" stroke-width="{max(1.2, w * 0.8):.1f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            '<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="6" stroke="{INK}" stroke-width="1" stroke-opacity=".55"/></pattern></defs>'
            f'<style>path.s0,path.s1{{fill:none;stroke:{INK};stroke-linecap:round;stroke-linejoin:round}}path.s0{{stroke-width:1.6}}'
            f'path.s1{{stroke-width:.8;opacity:.5}}text{{font:italic 16px Georgia,serif;fill:{INK}}}</style>'
            + "".join(parts) + "</svg>\n")


# ---- night: 8-bit pixels --------------------------------------------------------------------------------------
def pixels(bg, shapes, s=0.32):
    w, h = round(W * s), round(H * s)
    im = Image.new("RGB", (w, h), PAL.get(bg, PAL["night"]) if bg != "paper" else PAL["night"])
    dr = ImageDraw.Draw(im)
    # a horizon band of dark blue gives every scene the same night sky
    for s_ in shapes:
        k = s_[0]
        if k == "text":
            continue
        if k == "line":
            pts = [(x * s, y * s) for x, y in s_[1]]
            dr.line(pts, fill=PAL.get(s_[2], PAL["black"]) if s_[2] != "black" else PAL["paper"], width=max(1, round(s_[3] * s)))
            continue
        fill = PAL.get(s_[2]) if s_[2] else None
        if k == "poly":
            dr.polygon([(x * s, y * s) for x, y in s_[1]], fill=fill, outline=PAL["black"])
        elif k == "circle":
            cx, cy, r = s_[1]
            dr.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=fill, outline=PAL["black"])
        elif k == "ellipse":
            cx, cy, rx, ry = s_[1]
            dr.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=fill, outline=PAL["black"] if fill else PAL["metal"])
    # snap every pixel to the palette (no stray anti-aliased shades)
    pal = np.array([tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in PAL.values()], np.int32)
    a = np.asarray(im, np.int32)
    idx = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)
    return Image.fromarray(pal[idx].astype(np.uint8), "RGB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*"):
        f.unlink()
    for key, (bg, idea, shapes) in SK.items():
        name = key.replace(":", "-")
        (OUT / f"{name}.svg").write_text(svg(key, bg, shapes))
        pixels(bg, shapes).save(OUT / f"{name}-night.png", optimize=True)
    writing = json.loads((GEN / "writing.json").read_text())
    papers = json.loads((GEN / "papers.json").read_text())["papers"]
    def entry(key):
        bg, idea, _ = SK[key]
        name = key.replace(":", "-")
        return {"kind": "sketch", "day": f"/assets/plates/{name}.svg", "thumb": f"/assets/plates/{name}.svg", "night": f"/assets/plates/{name}-night.png",
                "w": W, "h": H, "alt": f"Sketch: {idea}.", "credit": ""}
    plates = {}
    for s in writing["series"]:
        plates[s["slug"]] = entry(s["slug"])
    for e in writing["external"]:
        plates[e["key"]] = entry(e["key"])
    for p in papers:
        plates[f"paper:{p['id']}"] = entry(p["topics"][0] if p["topics"] else "reuse")
    (GEN / "plates.json").write_text(json.dumps(plates, ensure_ascii=False, indent=1))
    print(f"plates: {len(SK)} sketches for {len(plates)} items")


if __name__ == "__main__":
    main()
