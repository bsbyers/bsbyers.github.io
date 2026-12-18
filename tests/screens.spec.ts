import { test, devices } from '@playwright/test';
import { ROUTES, slug } from './routes';

const VIEWS = [
  { name: 'desktop', opts: { viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 } },
  { name: 'iphone14', opts: { ...(({ defaultBrowserType, ...o }) => o)(devices['iPhone 14'] as any), deviceScaleFactor: 2 } },
];
for (const v of VIEWS) {
  test.describe(v.name, () => {
    test.use(v.opts as any);
    for (const mode of ['paper', 'underlayer'] as const) {
      for (const route of ROUTES) {
        test(`screenshot ${mode} ${route}`, async ({ page }) => {
          if (mode === 'underlayer') await page.addInitScript(() => localStorage.setItem('bsb-mode', 'underlayer'));
          await page.emulateMedia({ reducedMotion: 'reduce' });
          await page.goto(route, { waitUntil: 'networkidle' });
          await page.evaluate(() => document.fonts.ready);
          await page.waitForTimeout(300);
          const h = await page.evaluate(() => document.documentElement.scrollHeight);
          const w = page.viewportSize()!.width;
          // long essays: the top 5000 px is enough for review
          await page.screenshot({ path: `qa/screenshots/${slug(route)}--${mode}--${v.name}.jpg`, fullPage: true, type: 'jpeg', quality: 55,
            ...(h > 5000 ? { clip: { x: 0, y: 0, width: w, height: 5000 } } : {}) });
        });
      }
    }
  });
}
