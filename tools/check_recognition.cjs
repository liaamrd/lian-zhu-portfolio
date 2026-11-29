const { chromium } = require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');

const base = 'http://127.0.0.1:4177/';

(async () => {
  console.log('launching');
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  console.log('launched');
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  const failedResponses = [];
  const layouts = [];

  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => {
    if (response.url().startsWith(base) && response.status() >= 400) failedResponses.push(response.url());
  });

  fs.mkdirSync('tools/recognition-qa', { recursive: true });
  await page.goto(base + 'site/projects/music/#recognition', { waitUntil: 'domcontentloaded', timeout: 15000 });
  console.log('loaded');
  await page.locator('#recognition').scrollIntoViewIfNeeded();
  await page.evaluate(async () => {
    await document.fonts.ready;
    const images = [...document.querySelectorAll('#recognition img')];
    images.forEach(image => image.loading = 'eager');
    await Promise.all(images.map(image => image.decode().catch(() => {})));
  });

  for (const width of [1440, 1920, 900, 768, 390]) {
    console.log(`checking ${width}`);
    await page.setViewportSize({ width, height: 1000 });
    await page.locator('#recognition').scrollIntoViewIfNeeded();
    await page.evaluate(() => document.querySelectorAll('#recognition .reveal-pending').forEach(element => element.classList.remove('reveal-pending')));
    await page.waitForTimeout(300);

    const layout = await page.evaluate(() => {
      const boxes = selector => [...document.querySelectorAll(selector)].map(element => {
        const rect = element.getBoundingClientRect();
        return { x: rect.x, y: rect.y, width: rect.width, height: rect.height, bottom: rect.bottom };
      });
      const columns = selector => getComputedStyle(document.querySelector(selector)).gridTemplateColumns.split(' ').length;
      return {
        overflow: document.documentElement.scrollWidth > innerWidth + 1,
        headerColumns: columns('.recognition-heading'),
        metricColumns: columns('.recognition-stats'),
        cardColumns: columns('.recognition-cards'),
        header: boxes('.recognition-heading > *'),
        metrics: boxes('.recognition-stat'),
        cards: boxes('.recognition-card'),
        figures: boxes('.recognition-figure .figure-link'),
        captions: boxes('.recognition-figure figcaption'),
        links: boxes('.recognition-card > .text-link'),
        values: [...document.querySelectorAll('.recognition-stat strong')].map(node => node.textContent.trim()),
        imageSources: [...document.querySelectorAll('.recognition-figure img')].map(image => image.getAttribute('src')),
        imageDimensions: [...document.querySelectorAll('.recognition-figure img')].map(image => [image.getAttribute('width'), image.getAttribute('height')]),
      };
    });

    const expectedColumns = width <= 767 ? 1 : 2;
    assert.equal(layout.overflow, false);
    assert.equal(layout.headerColumns, width <= 767 ? 1 : 2);
    assert.equal(layout.metricColumns, width <= 767 ? 1 : 3);
    assert.equal(layout.cardColumns, expectedColumns);
    assert.deepEqual(layout.values, ['2021', '2×', '#91']);
    assert.ok(layout.imageSources[0].endsWith('music-beatport-ranking-wide.webp'));
    assert.ok(layout.imageSources[1].endsWith('music-source-00.webp'));
    assert.deepEqual(layout.imageDimensions[0], ['1260', '709']);

    if (width > 767) {
      assert.ok(layout.header[0].x < layout.header[1].x);
      assert.ok(Math.max(...layout.metrics.map(box => box.y)) - Math.min(...layout.metrics.map(box => box.y)) < 1);
      assert.ok(Math.max(...layout.metrics.map(box => box.width)) - Math.min(...layout.metrics.map(box => box.width)) < 1);
      assert.ok(Math.max(...layout.cards.map(box => box.width)) - Math.min(...layout.cards.map(box => box.width)) < 1);
      assert.ok(Math.max(...layout.cards.map(box => box.height)) - Math.min(...layout.cards.map(box => box.height)) < 1);
      assert.ok(Math.max(...layout.figures.map(box => box.y)) - Math.min(...layout.figures.map(box => box.y)) < 1);
      assert.ok(Math.max(...layout.figures.map(box => box.height)) - Math.min(...layout.figures.map(box => box.height)) < 1);
      assert.ok(Math.max(...layout.captions.map(box => box.y)) - Math.min(...layout.captions.map(box => box.y)) < 1);
      assert.ok(Math.max(...layout.links.map(box => box.bottom)) - Math.min(...layout.links.map(box => box.bottom)) < 1);
    }

    await page.locator('#recognition').screenshot({
      path: `tools/recognition-qa/recognition-${width}.png`,
      style: '.skip:not(:focus){visibility:hidden}',
    });
    console.log(`captured ${width}`);
    layouts.push({ width, ...layout });
  }

  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(base + 'site/projects/music/#recognition', { waitUntil: 'domcontentloaded', timeout: 15000 });
  for (const link of await page.locator('.recognition-figure [data-lightbox]').all()) {
    await link.scrollIntoViewIfNeeded();
    await link.click();
    assert.equal(await page.locator('dialog').evaluate(dialog => dialog.open), true);
    assert.ok((await page.locator('dialog img').getAttribute('src')).endsWith((await link.getAttribute('href')).split('/').pop()));
    await page.keyboard.press('Escape');
    assert.equal(await link.evaluate(element => element === document.activeElement), true);
  }

  assert.deepEqual(await page.locator('#recognition img').evaluateAll(images => images.filter(image => image.complete && !image.naturalWidth).map(image => image.src)), []);
  assert.deepEqual(errors, []);
  assert.deepEqual(failedResponses, []);

  const result = { result: 'PASS', layouts, lightboxes: 2, errors, failedResponses };
  fs.writeFileSync('tools/recognition-qa/results.json', JSON.stringify(result, null, 2));
  await browser.close();
  console.log(JSON.stringify({ result: result.result, widths: layouts.map(layout => layout.width), lightboxes: 2 }));
})().catch(error => {
  console.error(error);
  process.exit(1);
});
