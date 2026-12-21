import { test, expect } from '@playwright/test';

test('Konami code toggles the underlayer with a toast', async ({ page }) => {
  await page.goto('/');
  for (const k of ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a']) await page.keyboard.press(k);
  await expect(page.locator('body')).toHaveClass(/underlayer/);
  await expect(page.locator('#toast')).toContainText('welcome, fellow traveler');
  await page.reload();
  await expect(page.locator('body')).toHaveClass(/underlayer/);
});

test('toggle button switches modes and is remembered', async ({ page }) => {
  await page.goto('/papers/');
  await page.click('#toggle');
  await expect(page.locator('body')).toHaveClass(/underlayer/);
  await page.goto('/talks/');
  await expect(page.locator('body')).toHaveClass(/underlayer/);
});

test('typing entropy scatters the words, more each time, and puts them back', async ({ page }) => {
  await page.goto('/');
  const before = await page.locator('main').innerHTML();
  for (const lvl of [1, 2, 3, 1]) {
    await page.keyboard.type('entropy');
    await expect(page.locator('#toast')).toContainText('entropy increases. information restores order.');
    await expect(page.locator('.ew').first()).toBeAttached();
    expect(await page.evaluate(() => sessionStorage.getItem('bsb-entropy'))).toBe(String(lvl));
    await expect(page.locator('.ew')).toHaveCount(0, { timeout: 6000 });
    expect(await page.locator('main').innerHTML()).toBe(before);
  }
});

test('typing eggs ignore inputs', async ({ page }) => {
  await page.goto('/');
  await page.evaluate(() => { const i = document.createElement('input'); i.id = 'tmp'; document.body.prepend(i); });
  await page.focus('#tmp');
  await page.keyboard.type('voyager');
  await expect(page.locator('#voyager')).not.toHaveClass(/open/);
});

test('signature clicked three times opens the letter; Esc closes it', async ({ page }) => {
  await page.goto('/');
  for (let i = 0; i < 3; i++) await page.click('#sig');
  await expect(page.locator('#letter')).toHaveClass(/open/);
  await expect(page.locator('#letter')).toContainText('You found the letter');
  await page.keyboard.press('Escape');
  await expect(page.locator('#letter')).not.toHaveClass(/open/);
});

test('typing voyager opens the golden record and loads Spotify only then', async ({ page }) => {
  await page.goto('/margins/');
  expect(await page.locator('#voyager iframe').first().getAttribute('src')).toBeNull();
  await page.route('https://open.spotify.com/**', (r) => r.fulfill({ status: 200, body: '' }));
  await page.keyboard.type('voyager');
  await expect(page.locator('#voyager')).toHaveClass(/open/);
  await expect(page.locator('#voyager iframe').first()).toHaveAttribute('src', /12EazBCuka2FhDM9E6xuF6/);
  await expect(page.locator('#voyager')).toContainText('Tracks 1 and 26');
  await page.keyboard.press('Escape');
  await expect(page.locator('#voyager')).not.toHaveClass(/open/);
  await page.keyboard.type('voyager');
  await expect(page.locator('#voyager')).toHaveClass(/open/);
  await page.mouse.click(5, 5);
  await expect(page.locator('#voyager')).not.toHaveClass(/open/);
});

test('console greeting points to llms.txt', async ({ page }) => {
  const logs: string[] = [];
  page.on('console', (m) => logs.push(m.text()));
  await page.goto('/');
  expect(logs.join('\n')).toContain('Hello, reader of source.');
  expect(logs.join('\n')).toContain('/llms.txt');
});

test('view source ends the agent note with Ceci n\'est pas un site web', async ({ request }) => {
  const html = await (await request.get('/')).text();
  expect(html).toMatch(/<!--[\s\S]*Hello, agent\.[\s\S]*Ceci n'est pas un site web\.\s*-->/);
});

test('clicking the harmonograph retunes it', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('.ivname')).toHaveText('a perfect fifth');
  await page.click('.harmo-cv');
  await expect(page.locator('.ivname')).toHaveText('a perfect fourth');
  await page.click('.retune');
  await expect(page.locator('.ivname')).toHaveText('a major third');
});

test('every page has a markdown twin', async ({ request }) => {
  for (const p of ['/index.md', '/papers/index.md', '/writing/when-scarcity-inverts/index.md', '/llms.txt', '/llms-full.txt', '/cv.json', '/feed.xml', '/robots.txt', '/sitemap-index.xml']) {
    expect((await request.get(p)).status(), p).toBe(200);
  }
});

test('papers filter and BibTeX', async ({ page }) => {
  await page.goto('/papers/');
  await page.click('button[data-f="first"]');
  await expect(page.locator('#count')).toContainText('Showing');
  const visible = await page.locator('.paper:not(.hide)').count();
  expect(visible).toBeLessThan(35);
  await page.locator('.paper:not(.hide) summary').first().click();
  await expect(page.locator('.paper[open] pre')).toContainText('@');
});

test('obfuscated mail link builds a mailto only on use', async ({ page }) => {
  await page.goto('/work-with-me/');
  const a = page.locator('#speaker a.mail');
  expect(await a.getAttribute('href')).toBe('#contact');
  await a.hover();
  await expect(a).toHaveAttribute('href', /^mailto:[^@?]+@[^?]+\?subject=Speaking/);
});
