# 3D icon prototype (22 Dec 2026, not live)

Each icon is a real 3D scene (three.js, `scenes.js`), rendered headless in Chromium in five passes (lit shade, normals, depth, object id, glass mask) by `shoot.cjs`, then simplified by `stylize.py`:
day = ink edges from normals, depth and object boundaries, with hatching from the shading; night = 160 px pixel art in one hue (flat dither bands, clean silhouette).

To run: `npm install three@0.170.0` here, serve this folder on port 8765 (`python3 -m http.server 8765`), `mkdir out final`, `node shoot.cjs`, `python3 stylize.py`.
`test-icons.png` is what Brandon reviewed. Not wired into the site yet.
