// Copy scan over the built HTML. Brandon's own published text and titles are marked data-original and skipped.
// Fails on: em or en dashes, exclamation points, emoji, banned words, any e-mail address other than the placeholder.
import fs from 'node:fs';
import path from 'node:path';
import { walk, parse } from './_dom.mjs';

const dist = path.resolve(process.argv[2] || 'dist');
const BANNED = /\b(delve|delves|delving|tapestry|testament to|revolutionary|cutting-edge|seamless|seamlessly|game-changing|groundbreaking)\b/i;
const DASH = /[\u2013\u2014]/;
const EMOJI = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{1F1E6}-\u{1F1FF}]/u;
const EMAIL = /[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}/g;
const PLACEHOLDER = 'hello@example.com';
const errors = [];
// Brandon's own titles may contain dashes; they are allowed wherever they are quoted.
const W = JSON.parse(fs.readFileSync(path.resolve('src/data/generated/writing.json'), 'utf8'));
const ORIGINAL = W.series.flatMap((s) => s.versions.flatMap((v) => [v.title, v.subtitle])).filter((t) => t && /[\u2013\u2014]/.test(t));
const PAPERS = JSON.parse(fs.readFileSync(path.resolve('src/data/generated/papers.json'), 'utf8')).papers;
const TALKS = JSON.parse(fs.readFileSync(path.resolve('data/talks_press.json'), 'utf8'));
const SOURCES = [...PAPERS.flatMap((p) => [p.title, p.abstract, p.venue]), ...TALKS.flatMap((t) => [t.title, t.venue])].filter(Boolean);
ORIGINAL.push(...SOURCES.filter((t) => /[\u2013\u2014]/.test(t) && t.length < 200));
const quoted = (t) => t.trim().length > 20 && SOURCES.some((o) => o.includes(t.trim()));
const unquote = (t) => ORIGINAL.reduce((acc, o) => acc.split(o).join(''), t);
const skip = (el) => {
  for (let e = el; e; e = e.parentElement) {
    if (e.hasAttribute?.('data-original')) return true;
    if (['SCRIPT', 'STYLE', 'svg', 'SVG', 'NOSCRIPT', 'TEMPLATE'].includes(e.tagName)) return true;
  }
  return false;
};
for (const f of walk(dist)) {
  const rel = path.relative(dist, f);
  const raw = fs.readFileSync(f, 'utf8');
  for (const m of raw.match(EMAIL) || []) if (m !== PLACEHOLDER && !/\.(png|jpe?g|webp|svg|css|js|woff2?)$/.test(m)) errors.push(`${rel}: e-mail address in output: ${m}`);
  const doc = parse(raw);
  const texts = [];
  const tw = doc.createTreeWalker(doc.body, 4);
  for (let n = tw.nextNode(); n; n = tw.nextNode()) if (!skip(n.parentElement)) texts.push(n.data);
  for (const el of doc.querySelectorAll('[title],[alt],[aria-label],meta[name="description"],title')) {
    if (skip(el)) continue;
    for (const a of ['title', 'alt', 'aria-label', 'content']) if (el.getAttribute(a)) texts.push(el.getAttribute(a));
    if (el.tagName === 'TITLE') texts.push(el.textContent);
  }
  for (const t0 of texts) {
    const t = unquote(t0);
    if (DASH.test(t) && !quoted(t0)) errors.push(`${rel}: dash in copy: "${t.trim().slice(0, 90)}"`);
    if (/!(?=\s|$)/.test(t)) errors.push(`${rel}: exclamation point: "${t.trim().slice(0, 90)}"`);
    if (EMOJI.test(t)) errors.push(`${rel}: emoji: "${t.trim().slice(0, 90)}"`);
    const b = t.match(BANNED);
    if (b) errors.push(`${rel}: banned word "${b[0]}": "${t.trim().slice(0, 90)}"`);
  }
}
if (errors.length) { console.error([...new Set(errors)].join('\n')); console.error(`check_copy: ${errors.length} problem(s)`); process.exit(1); }
console.log('check_copy: no dashes, exclamation points, emoji, banned words or stray e-mail addresses in site copy');
