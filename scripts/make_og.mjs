// Share images (1200 x 630), run by hand: node scripts/make_og.mjs
// public/og.png is the default (signature on blank parchment); public/assets/og/<icon>.jpg shows a piece's icon.
import { chromium } from '@playwright/test';
import fs from 'node:fs';
const S = JSON.parse(fs.readFileSync('src/data/generated/signature.json', 'utf8'));
fs.mkdirSync('public/assets/og', { recursive: true });
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 } });
const page = (inner) => `<body style="margin:0;background:#f4efe4;height:630px;display:grid;place-items:center">${inner}</body>`;
await p.setContent(page(`<svg viewBox="0 0 ${S.w} ${S.h}" width="760"><path fill="#24386b" d="${S.d}"/></svg>`));
await p.screenshot({ path: 'public/og.png' });
const names = fs.readdirSync('public/assets/plates').filter((f) => f.endsWith('-day.webp')).map((f) => f.slice(0, -9));
for (const n of names) {
  await p.setContent(page(`<img height="540" src="data:image/webp;base64,${fs.readFileSync(`public/assets/plates/${n}-day.webp`).toString('base64')}">`));
  await p.waitForFunction(() => document.images[0].complete && document.images[0].naturalWidth > 0);
  await p.screenshot({ path: `public/assets/og/${n}.jpg`, type: 'jpeg', quality: 78 });
}
await b.close(); console.log(`og.png and ${names.length} share images`);
