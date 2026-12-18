// Internal links and anchors resolve; every page has its .md twin and declares it.
import fs from 'node:fs';
import path from 'node:path';
import { walk, parse } from './_dom.mjs';

const dist = path.resolve(process.argv[2] || 'dist');
const files = walk(dist);
const ids = new Map();
const docs = new Map();
for (const f of files) {
  const doc = parse(fs.readFileSync(f, 'utf8'));
  docs.set(f, doc);
  ids.set(f, new Set([...doc.querySelectorAll('[id]')].map((e) => e.id)));
}
const errors = [];
const resolve = (from, url) => {
  const [p] = url.split(/[?#]/);
  let target = p.startsWith('/') ? path.join(dist, p) : path.resolve(path.dirname(from), p || path.basename(from));
  if (fs.existsSync(target) && fs.statSync(target).isDirectory()) target = path.join(target, 'index.html');
  return target;
};
for (const [f, doc] of docs) {
  const rel = path.relative(dist, f);
  for (const el of doc.querySelectorAll('a[href], link[href], img[src], script[src], source[src], area[href]')) {
    const url = el.getAttribute('href') ?? el.getAttribute('src');
    if (!url || /^(https?:|mailto:|data:|javascript:|tel:)/.test(url) || url.startsWith('//')) continue;
    if (el.tagName === 'LINK' && /preconnect|dns-prefetch/.test(el.getAttribute('rel') || '')) continue;
    if (url.startsWith('#')) {
      if (url.length > 1 && !ids.get(f).has(decodeURIComponent(url.slice(1)))) errors.push(`${rel}: missing anchor ${url}`);
      continue;
    }
    const target = resolve(f, url);
    if (!fs.existsSync(target)) { errors.push(`${rel}: broken link ${url}`); continue; }
    const hash = url.split('#')[1];
    if (hash && target.endsWith('.html') && ids.has(target) && !ids.get(target).has(decodeURIComponent(hash))) errors.push(`${rel}: missing anchor ${url}`);
  }
  const twin = f.endsWith('index.html') ? f.replace(/index\.html$/, 'index.md') : f.replace(/\.html$/, '.md');
  if (!fs.existsSync(twin)) errors.push(`${rel}: no .md twin`);
  const alt = doc.querySelector('link[rel="alternate"][type="text/markdown"]');
  if (!alt) errors.push(`${rel}: no rel=alternate text/markdown`);
  else if (!fs.existsSync(resolve(f, alt.getAttribute('href')))) errors.push(`${rel}: alternate md ${alt.getAttribute('href')} missing`);
}
if (errors.length) { console.error(errors.join('\n')); console.error(`check_links: ${errors.length} problem(s)`); process.exit(1); }
console.log(`check_links: ${files.length} pages, all internal links, anchors and .md twins OK`);
