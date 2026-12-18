// Build-time: a simple equirectangular land outline (Natural Earth 110m via world-atlas) as one SVG path.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { feature } from 'topojson-client';
const require = createRequire(import.meta.url);
const topo = require('world-atlas/land-110m.json');
const land = feature(topo, topo.objects.land);
// latitudes 78N to 58S keep the inhabited world and drop Antarctica
const W = 1000, TOP = 78, BOT = -58, H = Math.round(W * (TOP - BOT) / 360);
const px = ([lon, lat]) => [((lon + 180) / 360) * W, ((TOP - lat) / (TOP - BOT)) * H];
let d = '';
const ring = (r) => {
  if (Math.max(...r.map((p) => p[1])) < -60) return;
  const pts = r.map(px);
  let s = '';
  pts.forEach(([x, y], i) => {
    const jump = i > 0 && Math.abs(x - pts[i - 1][0]) > W / 2;
    s += (i === 0 || jump ? 'M' : 'L') + `${x.toFixed(0)},${y.toFixed(0)}`;
  });
  d += s + 'Z';
};
for (const f of land.features) {
  const g = f.geometry;
  const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  for (const p of polys) for (const r of p) ring(r);
}
fs.writeFileSync(process.argv[2], JSON.stringify({ width: W, height: H, top: TOP, bottom: BOT, land: d }));
console.log(`world map: ${(d.length / 1024).toFixed(0)} KB path`);
