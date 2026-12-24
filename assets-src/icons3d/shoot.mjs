// Renders every scene (or those named on the command line) to PNG passes at each size. node assets-src/icons3d/shoot.mjs [names]
import { chromium } from '@playwright/test';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(import.meta.dirname, '../..'), OUT = path.join(ROOT, '.cache/icons3d');
fs.mkdirSync(OUT, { recursive: true });
const TYPES = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
await new Promise((r) => srv.on('listening', r));
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('pageerror', (e) => console.error('page:', e.message)); p.on('console', (m) => m.type() === 'error' && !/favicon|404/.test(m.text()) && console.error(m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/assets-src/icons3d/render.html`); await p.waitForFunction(() => window.ready, null, { timeout: 60000 });
const all = await p.evaluate(() => window.SCENE_NAMES), want = process.argv.slice(2);
for (const s of want.length ? want : all) for (const [tag, W, H] of [['day', 1800, 1200], ['night', 168, 112], ['nthumb', 120, 80]]) {
  try { const o = await p.evaluate(([s, W, H]) => window.renderScene(s, W, H, W < 200 ? 0.94 : 0.9), [s, W, H]); fs.rmSync(path.join(OUT, `${s}-${tag}-glass.png`), { force: true }); for (const [k, v] of Object.entries(o)) fs.writeFileSync(path.join(OUT, `${s}-${tag}-${k}.png`), Buffer.from(v.split(',')[1], 'base64')); } catch (e) { console.error(s, e.message.split('\n')[0]); break; }
}
await b.close(); srv.close(); console.log('rendered', (want.length ? want : all).length, 'scenes');
