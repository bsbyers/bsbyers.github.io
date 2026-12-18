// Build-time layout for the taste constellation: artists pulled toward their cluster's anchor, linked by co-occurrence.
import fs from 'node:fs';
import { forceSimulation, forceLink, forceManyBody, forceX, forceY, forceCollide } from 'd3-force';
const file = process.argv[2];
const m = JSON.parse(fs.readFileSync(file, 'utf8'));
const anchors = {};
m.order.forEach((k, i) => { const a = (i / m.order.length) * Math.PI * 2 - Math.PI / 2; anchors[k] = [Math.cos(a) * 300, Math.sin(a) * 230]; });
const nodes = m.artists.map((a, i) => ({ ...a, x: anchors[a.cluster][0] + (i % 7) * 3, y: anchors[a.cluster][1] + (i % 5) * 3 }));
const idx = new Map(nodes.map((n) => [n.name, n]));
const maxW = Math.max(...m.edges.map((e) => e.w));
const links = m.edges.map((e) => ({ source: idx.get(e.a), target: idx.get(e.b), w: e.w }));
const sim = forceSimulation(nodes)
  .force('link', forceLink(links).distance(60).strength((l) => 0.02 + 0.1 * (l.w / maxW)))
  .force('charge', forceManyBody().strength(-40))
  .force('x', forceX((d) => anchors[d.cluster][0]).strength(0.12))
  .force('y', forceY((d) => anchors[d.cluster][1]).strength(0.12))
  .force('collide', forceCollide((d) => 4 + Math.sqrt(d.tracks)))
  .stop();
for (let i = 0; i < 500; i++) sim.tick();
m.artists = nodes.map(({ index, vx, vy, ...n }) => ({ ...n, x: Math.round(n.x), y: Math.round(n.y) }));
m.anchors = anchors;
fs.writeFileSync(file, JSON.stringify(m));
console.log('artists laid out');
