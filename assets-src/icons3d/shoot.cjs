const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1200, height: 780 } });
  p.on('pageerror', (e) => console.log('ERR', String(e))); p.on('console', (m) => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
  for (const s of ['hourglass', 'ot', 'dome']) for (const pass of ['shade', 'normal', 'depth', 'id', 'glass']) {
    await p.goto(`http://localhost:8765/render.html?scene=${s}&pass=${pass}`);
    await p.waitForFunction(() => window.done === true, null, { timeout: 30000 });
    const data = await p.evaluate(() => document.querySelector('canvas').toDataURL('image/png'));
    require('fs').writeFileSync(`out/${s}-${pass}.png`, Buffer.from(data.split(',')[1], 'base64'));
  }
  await b.close();
})();
