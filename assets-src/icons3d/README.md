# Icons

Each icon is a 3D scene (`scenes.js`, three.js), rendered headless in Chromium in several passes (`lib.js`, `shoot.mjs`) and simplified by `stylize.py`:

- day: ink. Line weight follows importance, hatching follows each face, real cast shadows, one accent colour. A bolder drawing without hatching for list thumbnails.
- night: not derived from the 3D scene. Flat 60 x 40 sprites drawn by hand in `sprites.py`, one colour, no shading.

Run by hand from the repository root; outputs are committed, so the site build needs none of this:

    node assets-src/icons3d/shoot.mjs [names]         # passes into .cache/icons3d
    python3 assets-src/icons3d/stylize.py [names]     # public/assets/plates (numpy, pillow)
    python3 assets-src/icons3d/sprites.py [names]     # night icons
    node scripts/make_og.mjs                          # share images
    python3 scripts/build_plates.py                   # which piece shows which icon
