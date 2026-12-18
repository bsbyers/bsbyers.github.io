// Build-time layout for the constellation: d3-force with radial rings. Writes static coordinates.
import fs from 'node:fs';
import { forceSimulation, forceLink, forceManyBody, forceRadial, forceCollide } from 'd3-force';

const [, , inFile, outFile] = process.argv;
const g = JSON.parse(fs.readFileSync(inFile, 'utf8'));
const R = { me: 0, concept: 165, coauthor: 300, kindred: 360, canon: 455 };
const nodes = g.nodes.map((n) => ({ ...n }));
const byId = new Map(nodes.map((n) => [n.id, n]));
// seed each ring evenly so the result is stable and spread
const rings = {};
nodes.forEach((n) => (rings[n.kind] ||= []).push(n));
Object.entries(rings).forEach(([k, list]) => list.forEach((n, i) => {
  const a = (i / list.length) * Math.PI * 2 + (k === 'concept' ? 0 : k === 'canon' ? 0.2 : 0.1);
  n.x = Math.cos(a) * R[k]; n.y = Math.sin(a) * R[k];
}));
const me = byId.get('me'); me.fx = 0; me.fy = 0;
const links = g.edges.map((e) => ({ source: e.a, target: e.b, w: e.w }));
const sim = forceSimulation(nodes)
  .force('link', forceLink(links).id((d) => d.id).distance((l) => Math.abs(R[l.source.kind] - R[l.target.kind]) || 40).strength(0.05))
  .force('charge', forceManyBody().strength(-60))
  .force('radial', forceRadial((d) => R[d.kind], 0, 0).strength(1))
  .force('collide', forceCollide((d) => (d.kind === 'concept' ? 34 : d.kind === 'canon' ? 30 : 16)))
  .stop();
for (let i = 0; i < 600; i++) sim.tick();
const round = (v) => Math.round(v * 10) / 10;
const out = {
  ...g,
  viewBox: [-560, -520, 1120, 1040],
  nodes: nodes.map((n) => {
    const { vx, vy, index, fx, fy, ...rest } = n;
    return { ...rest, x: round(n.x), y: round(n.y) };
  }),
};
fs.writeFileSync(outFile, JSON.stringify(out));
console.log(`layout: ${out.nodes.length} nodes placed`);
