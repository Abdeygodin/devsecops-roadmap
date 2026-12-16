// Run with Playwright available in NODE_PATH. The site itself has no build step.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {chromium, firefox} = require('playwright');

async function run() {
  const base = process.argv[2] || 'http://127.0.0.1:18197/';
  const browser = await (process.env.BROWSER === 'firefox' ? firefox : chromium).launch();
  const errors = [];
  try {
    const page = await browser.newPage({reducedMotion: 'reduce'});
    page.setDefaultTimeout(6000);
    page.on('pageerror', err => errors.push(err.message));
    if (!process.argv[2]) {
      const body = readFileSync(join(__dirname, '..', 'index.html'));
      await page.route('**/*', route => route.request().url().startsWith(base)
        ? route.fulfill({contentType: 'text/html; charset=utf-8', body}) : route.abort());
    }
    const load = async (hash = '') => {
      // A fresh navigation exercises the initial state as well as hash changes.
      await page.goto('about:blank');
      await page.goto(base + hash, {waitUntil: 'load'});
    };
    const count = async n => assert.equal(await page.locator('#progress-text').innerText(), n + ' / 40');
    const ids = () => page.locator('.check-item:checked').evaluateAll(els =>
      els.map(el => Number(el.dataset.checkid)).sort((a, b) => a - b));
    await load();
    await count(0);
    const checkStyle = () => page.locator('.check-text').first().evaluate(el => getComputedStyle(el).textDecorationLine);
    assert.equal(await checkStyle(), 'none');
    await page.locator('.check-text').first().click();
    await count(1);
    assert.equal(await checkStyle(), 'line-through');
    await page.locator('.check-text').first().click();
    await count(0);
    assert.equal(await checkStyle(), 'none');
    await page.evaluate(() => localStorage.clear());
    assert.equal(await page.locator('.phase').count(), 12);
    assert.equal(await page.locator('.module').count(), 123);
    assert.equal(await page.locator('.spec-card').count(), 7);
    assert.deepEqual(await page.evaluate(() => {
      const keys = [...document.querySelectorAll('[id]')].map(el => el.id);
      return keys.filter((k, i) => keys.indexOf(k) !== i)
        .concat([...document.querySelectorAll('a[href^="#"]')].filter(a =>
          !keys.includes(a.hash.slice(1))).map(a => a.hash));
    }), []);
    assert.deepEqual(await page.locator('.check-item').evaluateAll(els =>
      els.map(el => Number(el.dataset.checkid)).sort((a, b) => a - b)),
      Array.from({length:40}, (_, i) => i + 1));
    await page.locator('[data-track="devops"]').click();
    await page.reload();
    assert.equal(await page.locator('.phase.review').count(), 2);
    assert.equal(await page.locator('#p0-8').isVisible(), false);
    await page.locator('#agents a[href="#p0-8"]').click();
    await page.locator('#p0-8').waitFor();
    await page.locator('.briefing a[href="#outlook"]').click();
    await page.waitForURL('**/#outlook');
    for (const id of ['ci-case', 'shadow-case']) {
      const exercise = page.locator('#' + id);
      await exercise.locator(':scope > summary').click();
      await exercise.locator('.answer summary').press('Enter');
      await exercise.locator('.answer p').waitFor();
    }
    await page.locator('#outlook a[href="#p1-6"]').click();
    await page.locator('#p1-6').waitFor();
    await page.locator('#p1-6 a[href="#outlook"]').click();
    await page.waitForURL('**/#outlook');
    await page.locator('#outlook a[href="#s1-8"]').click();
    await page.locator('#s1-8').waitFor();
    await page.fill('#snavSearch', 'shadow ai');
    await page.locator('#s1-8.search-hit').waitFor();
    await page.keyboard.press('Escape');
    await page.keyboard.press('/');
    await page.keyboard.type('sandbox');
    await page.locator('#p1-10.search-hit').waitFor();
    assert.equal(await page.locator('#p1-10').isVisible(), true);
    await page.fill('#snavSearch', 'неттакогослова');
    await page.locator('#searchEmpty').waitFor();
    await page.keyboard.press('Escape');
    assert.equal(await page.locator('.searching').count(), 0);
    await page.locator('[data-track="all"]').click();
    await page.locator('.controls button').first().click();
    assert.equal(await page.locator('.phase.open').count(), 12);
    for (const width of [320, 375, 720, 721, 768, 1024, 1151, 1440]) {
      await page.setViewportSize({width, height: 830});
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
      const rows = await page.locator('.briefing a').evaluateAll(links =>
        new Set(links.map(link => link.offsetTop)).size);
      assert.equal(rows, width <= 720 ? 3 : width <= 1150 ? 2 : 1, 'Navigation at width ' + width);
      assert.equal(await page.evaluate(() => {
        const h = document.querySelector('h1');
        return h.offsetHeight < parseFloat(getComputedStyle(h).lineHeight) * 2.1;
      }), true, 'Title wraps at width ' + width);
    }
    await page.locator('.controls button').nth(1).click();
    assert.equal(await page.locator('.phase.open').count(), 0);
    await page.locator('#phase-3 button').press('Enter');
    assert.equal(await page.locator('#phase-3 button').getAttribute('aria-expanded'), 'true');
    await page.locator('#phase-3 button').press('Space');
    assert.equal(await page.locator('#phase-3 button').getAttribute('aria-expanded'), 'false');
    await load('#p3-15');
    assert.equal(await page.locator('#p3-15').isVisible(), true);
    await page.evaluate(() => localStorage.setItem('dso_checklist', JSON.stringify(['1', '33'])));
    await load();
    assert.deepEqual(await ids(), [1, 33]);
    await page.locator('[data-checkid="40"]').click();
    await count(3);
    assert.equal(await page.evaluate(() => encodeGate()), '8000000081');
    await load('#gate=400000000');
    await page.locator('#gateImport').waitFor();
    assert.deepEqual(await ids(), [1, 33, 40]);
    await page.locator('#gateImport button').first().click();
    assert.deepEqual(await ids(), [1, 2, 33, 40]);
    await load('#gate=v2.fffffffffe');
    await page.locator('#gateImport button').last().click();
    await count(4);
    for (const bad of ['#gate=f', '#gate=00000000f', '#gate=v2.xxx', '#gate=v2.fffffffffff']) {
      await load(bad);
      await count(4);
      assert.match(await page.locator('#gateNotice').innerText(), /Некорректная/);
    }
    page.once('dialog', d => d.dismiss());
    await page.locator('[onclick="resetGate()"]').click();
    await count(4);
    page.once('dialog', d => d.accept());
    await page.locator('[onclick="resetGate()"]').click();
    await load();
    await count(0);
    await load('#gate=ffffffff8');
    await count(33);
    await page.evaluate(() => localStorage.clear());
    await load('#gate=v2.000000007f');
    assert.deepEqual(await ids(), [34,35,36,37,38,39,40]);
    await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {value: undefined}));
    await page.locator('[onclick="copyGateLink()"]').click();
    assert.match(await page.inputValue('#gateLinkInput'), /#gate=v2\.000000007f$/);
    await page.locator('[data-checkid="12"]').click();
    assert.equal(await page.locator('#gateLinkFallback').isVisible(), false);
    await page.reload();
    await count(8);
    await page.addInitScript(() => Object.defineProperty(window, 'localStorage', {
      get() { throw new Error('Storage unavailable'); }
    }));
    await load();
    await page.locator('[data-checkid="4"]').press('Space');
    await count(1);
    assert.match(await page.locator('#gateNotice').innerText(), /недоступно/);
    assert.deepEqual(errors, []);
    console.log('OK', browser.browserType().name(), process.argv[2] || 'local HTML');
  } finally {
    await browser.close();
  }
}
run().catch(e => { console.error(e); process.exitCode = 1; });
