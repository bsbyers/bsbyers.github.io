import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { ROUTES } from './routes';

for (const mode of ['paper', 'underlayer'] as const) {
  for (const route of ROUTES) {
    test(`${mode} ${route}: loads, no console errors, no external requests, axe clean`, async ({ page }) => {
      const errors: string[] = [];
      const external: string[] = [];
      page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
      page.on('pageerror', (e) => errors.push(e.message));
      page.on('request', (r) => { const u = new URL(r.url()); if (!['localhost', '127.0.0.1'].includes(u.hostname) && u.protocol.startsWith('http')) external.push(r.url()); });
      if (mode === 'underlayer') await page.addInitScript(() => localStorage.setItem('bsb-mode', 'underlayer'));
      await page.emulateMedia({ reducedMotion: 'reduce' });
      const res = await page.goto(route, { waitUntil: 'networkidle' });
      expect(res?.status()).toBe(route === '/404.html' ? 200 : 200);
      await expect(page.locator('body')).toHaveClass(mode === 'underlayer' ? /underlayer/ : /^(?!.*underlayer).*$/);
      const axe = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze();
      const bad = axe.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical');
      expect(bad.map((v) => `${v.id}: ${v.nodes.slice(0, 3).map((n) => n.target.join(' ')).join(' | ')}`)).toEqual([]);
      expect(errors).toEqual([]);
      expect(external).toEqual([]);
    });
  }
}

test('constellation pull-downs fill the panel and a deep link opens its list', async ({ page }) => {
  await page.goto('/constellation/');
  await page.selectOption('[data-cg-pick="cluster"]', 'materials');
  await expect(page.locator('[data-cg-panel] h3')).toHaveText(/critical materials/i);
  const pick = page.locator('[data-cg-pick="node"]');
  await pick.selectOption({ index: 3 });
  await expect(page.locator('[data-cg-panel] h3 a')).toBeVisible();
  await expect(page.locator('[data-cg-pick="cluster"]')).toHaveValue('');
  await expect(page.locator('.lists > details[open]')).toHaveCount(0);
  const id = await page.locator('.canon').first().getAttribute('id');
  await page.goto('/shelf/');
  await page.goto(`/constellation/#${id}`);
  await expect(page.locator(`#${id}`)).toBeVisible();
});

test('papers under review sit last, and the filter shows only them', async ({ page }) => {
  await page.goto('/papers/');
  const chip = page.locator('#f-review');
  await expect(chip).toHaveAttribute('aria-pressed', 'false');
  expect(await page.evaluate(() => !!(document.getElementById('plist')!.compareDocumentPosition(document.getElementById('under-review')!) & 4))).toBe(true);
  await chip.click();
  await expect(page.locator('#plist')).toBeHidden();
  await expect(page.locator('#under-review')).toBeVisible();
  await chip.click();
  await expect(page.locator('#plist')).toBeVisible();
});

for (const path of ['/', '/papers/', '/writing/when-scarcity-inverts/']) {
  test(`menu stays at the top while scrolling: ${path}`, async ({ page }) => {
    await page.goto(path);
    await page.evaluate(() => window.scrollTo({ top: 1500, behavior: 'instant' as ScrollBehavior }));
    await expect.poll(() => page.evaluate(() => scrollY)).toBeGreaterThan(1000);
    const box = await page.locator('#mast').boundingBox();
    expect(box!.y).toBeGreaterThanOrEqual(0);
    expect(box!.y).toBeLessThan(5);
    await expect(page.locator('#sitenav a').first()).toBeVisible();
  });
}
