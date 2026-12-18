// Render public/og.png (1200 x 630) from the built home page hero. Run after a build with the preview server up.
import { chromium } from 'playwright';
const url = process.argv[2] || 'http://localhost:4321/';
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
await p.emulateMedia({ reducedMotion: 'reduce' });
await p.goto(url, { waitUntil: 'networkidle' });
await p.evaluate(() => document.fonts.ready);
await p.addStyleTag({ content: '.mast{display:none}.hero{min-height:630px!important;padding:0 20px!important}' });
await p.waitForTimeout(300);
await p.screenshot({ path: 'public/og.png', clip: { x: 0, y: 0, width: 1200, height: 630 } });
await b.close();
console.log('og.png written');
