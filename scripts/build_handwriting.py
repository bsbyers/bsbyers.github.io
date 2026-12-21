"""Brandon's handwriting font and signature, from the two Calligraphr sheets in assets-src/handwriting/.

Run by hand (needs opencv-python-headless, potracer, fonttools, brotli):  python3 scripts/build_handwriting.py
Writes public/fonts/BrandonHand.woff2 and src/data/generated/signature.json (an SVG path for the footer).

1. Each photo is rectified with the four corner markers into one canonical frame, so both sheets share a scale.
2. The grid is found from its long ruled lines; each cell's writing area is cut out.
3. Ink is separated from paper and the light grid by local contrast (pen ink is far darker than the ruling).
4. Each cell holds two or three samples; the first one is kept. Its outline is traced with potrace.
5. All glyphs share one baseline (measured from the lowercase letters without descenders) and one scale,
   and become a CFF font. '.', '-' and space are derived (the sheets have no cells for them).
"""
import json, pathlib, sys

import cv2
import numpy as np
import potrace
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets-src" / "handwriting"
W, H, P = 2000, 2700, 120

SHEET1 = ["!\"%&'(", "),/012", "3456789:", ";?@ABCDE", "FGHIJKLM", "NOPQRSTU", "VWZYXabc", "defghijk"]  # Z and X cells swapped by hand on the sheet
SHEET2 = ["lmnopq", "rstuvw", "xyz"]
DESCENDERS = set("gjpqyfz,;")


def rectify(path):
    im = cv2.imread(str(path))
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 51, 15)
    cs, hier = cv2.findContours(th, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    cand = []
    for i, c in enumerate(cs):
        a = cv2.contourArea(c)
        if not 1500 < a < 40000:
            continue
        p = cv2.approxPolyDP(c, 0.05 * cv2.arcLength(c, True), True)
        x, y, w, h = cv2.boundingRect(p)
        if len(p) == 4 and 0.75 < w / h < 1.33 and hier[0][i][2] >= 0:
            cand.append((x + w / 2, y + h / 2))
    hh, ww = g.shape
    src = np.float32([min(cand, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2) for cx, cy in [(0, 0), (ww, 0), (0, hh), (ww, hh)]])
    dst = np.float32([[P, P], [W + P, P], [P, H + P], [W + P, H + P]])
    return cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, dst), (W + 2 * P, H + 2 * P), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))


def grid(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 12)
    hk = cv2.morphologyEx(th, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (300, 1)))
    vk = cv2.morphologyEx(th, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 250)))
    def grp(a):
        out = []
        for v in a:
            if out and v - out[-1][-1] <= 6:
                out[-1].append(v)
            else:
                out.append([v])
        return [int(np.mean(x)) for x in out]
    rows = grp(np.where(hk.sum(1) > 255 * 600)[0])
    cols = grp(np.where(vk.sum(0) > 255 * 500)[0])
    return rows, cols


def ink(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(cv2.dilate(g, np.ones((15, 15), np.uint8)), (0, 0), 15)
    norm = g / np.maximum(bg, 1)
    m = (norm < 0.6).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
    return m


def first_sample(mask, split=True):
    """Group connected components into samples by horizontal overlap and return the leftmost sample's mask."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask, 8)
    comps = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 12]
    if not comps:
        return None
    comps.sort(key=lambda i: st[i, 0])
    groups = []
    for i in comps:
        x0, x1 = st[i, 0], st[i, 0] + st[i, 2]
        if groups and x0 <= groups[-1][1] + 10:
            groups[-1][1] = max(groups[-1][1], x1)
            groups[-1][2].append(i)
        else:
            groups.append([x0, x1, [i]])
    s = np.isin(lab, groups[0][2]).astype(np.uint8)
    # two samples written close together: split along the slant of the hand, at an empty (or the emptiest) column
    ys, xs = np.nonzero(s)
    slant = 0.32  # the hand leans right by about 18 degrees
    xp = xs + (ys - ys.mean()) * slant
    lo_x, hi_x = xp.min(), xp.max()
    bins = np.arange(int(lo_x), int(hi_x) + 2)
    col, _ = np.histogram(xp, bins=bins)
    n = len(col)
    lo, hi = int(n * 0.3), int(n * 0.7)
    cut = None
    empty = [i for i in range(lo, hi) if col[i] == 0]
    if empty and col[: min(empty)].sum() > 0.25 * col.sum() and col[max(empty):].sum() > 0.25 * col.sum():
        cut = min(empty, key=lambda i: abs(i - n / 2))
    elif hi_x - lo_x > 140:
        cut = lo + int(np.argmin(col[lo:hi]))
    if cut is not None and split:
        drop = xp >= bins[cut]
        s[ys[drop], xs[drop]] = 0
    return s


def cells(img, layout):
    rows, cols = grid(img)
    m = ink(img)
    out = {}
    for r, line in enumerate(layout):
        top, bot = rows[2 * r + 1], rows[2 * r + 2]
        for c, ch in enumerate(line):
            x0, x1 = cols[c], cols[c + 1]
            area = m[top + 6 : bot - 4, x0 + 6 : x1 - 6]
            s = first_sample(area, split=ch not in '"')
            if s is not None:
                out[ch] = (s, top + 6)  # mask in cell coordinates, and the cell's top in sheet coordinates
    return out, rows


def trace(mask):
    bm = potrace.Bitmap(mask == 0)  # potracer reads the array as an image: dark (False) pixels are the ink
    return bm.trace(turdsize=6, alphamax=1.0, opticurve=True, opttolerance=0.3)


def main():
    img1, img2 = rectify(SRC / "sheet-1-symbols-A-k.jpg"), rectify(SRC / "sheet-2-l-z-signature.jpg")
    g1, rows1 = cells(img1, SHEET1)
    g2, rows2 = cells(img2, SHEET2)
    glyphs = {**g1, **g2}
    # baseline: bottom of lowercase letters without descenders, measured from the top of their writing area
    def bottom(ch):
        s, _ = glyphs[ch]
        ys = np.where(s.any(1))[0]
        return ys[-1]
    base = float(np.median([bottom(c) for c in "acemnorsuvwx" if c in glyphs]))
    xh = float(np.median([bottom(c) - np.where(glyphs[c][0].any(1))[0][0] for c in "acemnorsuvwx" if c in glyphs]))
    caps = float(np.median([bottom(c) - np.where(glyphs[c][0].any(1))[0][0] for c in "ABCDEHKMNORSTUVWX" if c in glyphs]))
    UPM = 1000
    k = 700 / caps          # cap height 700 units
    print(f"baseline {base:.0f}px from cell top, x-height {xh:.0f}px, cap height {caps:.0f}px, scale {k:.3f} units/px", file=sys.stderr)
    SB = 14
    LOWER_SB = -22
    fb = FontBuilder(UPM, isTTF=False)
    order = [".notdef", "space"]
    cmap, charstrings, metrics = {32: "space"}, {}, {}
    pen = T2CharStringPen(260, None); charstrings[".notdef"] = pen.getCharString(); metrics[".notdef"] = (260, 0)
    pen = T2CharStringPen(250, None); charstrings["space"] = pen.getCharString(); metrics["space"] = (250, 0)
    def build(name, mask, extra_dy=0.0, sb=None):
        sb = SB if sb is None else sb
        xs = np.where(mask.any(0))[0]
        x0, x1 = xs[0], xs[-1]
        adv = int(round((x1 - x0 + 1) * k)) + 2 * sb
        pen = T2CharStringPen(adv, None)
        for curve in trace(mask):
            def pt(p):
                return (round((p.x - x0) * k + sb), round((base - p.y) * k + extra_dy))
            pen.moveTo(pt(curve.start_point))
            for seg in curve.segments:
                if seg.is_corner:
                    pen.lineTo(pt(seg.c)); pen.lineTo(pt(seg.end_point))
                else:
                    pen.curveTo(pt(seg.c1), pt(seg.c2), pt(seg.end_point))
            pen.closePath()
        charstrings[name] = pen.getCharString()
        metrics[name] = (adv, sb)
        order.append(name)
    for ch, (mask, _) in sorted(glyphs.items()):
        name = f"uni{ord(ch):04X}"
        # lowercase letters overlap their neighbours slightly, so the strokes nearly join as in his hand
        build(name, mask, sb=LOWER_SB if ch.islower() else 0 if ch.isupper() else SB)
        cmap[ord(ch)] = name
    # derived: '.' is the lower dot of ':'; '-' is a short stroke at x-height/2 with the pen's width
    colon = glyphs[":"][0]
    n, lab, st, _ = cv2.connectedComponentsWithStats(colon, 8)
    low = max(range(1, n), key=lambda i: st[i, 1])
    build("period", (lab == low).astype(np.uint8)); cmap[ord(".")] = "period"
    stroke = 6  # about the pen's width on the rectified sheets
    dash = np.zeros(glyphs["a"][0].shape, np.uint8)
    yy = int(base - xh * 0.45)
    cv2.line(dash, (4, yy + 2), (int(xh * 0.9), yy - 2), 1, stroke)
    build("hyphen", dash); cmap[ord("-")] = "hyphen"
    for alias, src in ((0x2019, "'"), (0x201C, '"'), (0x201D, '"')):
        if ord(src) in cmap:
            cmap[alias] = cmap[ord(src)]
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupCFF("BrandonHand-Regular", {"FullName": "Brandon Hand"}, charstrings, {})
    fb.setupHorizontalMetrics({g: metrics[g] for g in order})
    fb.setupHorizontalHeader(ascent=900, descent=-300)
    fb.setupNameTable({"familyName": "Brandon Hand", "styleName": "Regular",
                       "copyright": "Handwriting of Brandon S. Byers, 2026. All rights reserved.",
                       "description": "Traced from two Calligraphr sheets for bsbyers.github.io; one sample per character."})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-300, sTypoLineGap=100, usWinAscent=1000, usWinDescent=350, sxHeight=int(xh * k), sCapHeight=700)
    fb.setupPost()
    out = ROOT / "public" / "fonts"
    out.mkdir(parents=True, exist_ok=True)
    fb.font.flavor = "woff2"
    fb.save(str(out / "BrandonHand.woff2"))
    print(f"BrandonHand.woff2: {len(cmap)} characters", file=sys.stderr)

    # signature: the second, larger signature row on sheet 2
    rows, cols = grid(img2)
    top, bot = rows[9], rows[10]
    m = ink(img2)[top + 4 : bot - 4, cols[1] + 6 : cols[6] - 6]
    # the signature crosses the ruled grid: remove long straight lines, then bridge the hairline gaps they leave
    lines = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 120))) | \
        cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (120, 1)))
    m = m & (1 - cv2.dilate(lines, np.ones((1, 3), np.uint8)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (7, 3)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 15 and not (st[i, cv2.CC_STAT_HEIGHT] < 10 and st[i, cv2.CC_STAT_WIDTH] > 150)]
    sig = np.isin(lab, keep).astype(np.uint8)
    ys, xs = np.where(sig)
    sig = sig[ys.min() - 4 : ys.max() + 5, xs.min() - 4 : xs.max() + 5]
    d = []
    for curve in trace(sig):
        f = lambda p: f"{p.x:.1f} {p.y:.1f}"
        d.append("M" + f(curve.start_point))
        for seg in curve.segments:
            d.append(("L" + f(seg.c) + "L" + f(seg.end_point)) if seg.is_corner else ("C" + f(seg.c1) + " " + f(seg.c2) + " " + f(seg.end_point)))
        d.append("Z")
    (ROOT / "src" / "data" / "generated" / "signature.json").write_text(json.dumps({"w": sig.shape[1], "h": sig.shape[0], "d": "".join(d)}))
    print(f"signature: {sig.shape[1]} x {sig.shape[0]} px traced", file=sys.stderr)


if __name__ == "__main__":
    main()
