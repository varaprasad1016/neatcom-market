// Shoot the scene's poster frames into assets/, so a page can show the
// vehicle without loading 1.4 MB of WebGL until somebody asks for it.
//
//   node poster.js http://127.0.0.1:8777/scene3d/ ../assets
//
// Needs playwright-core and a local Chrome. Run it again after changing the
// scene, and commit the output: the build does not shell out to a browser.
const { chromium } = require('playwright-core');
const path = require('path');

const [url, outDir] = process.argv.slice(2);

const FRAMES = [
  // name, query, viewport
  ['blind-spot-poster', 'view=corner', [1600, 900]],
  ['coverage-poster', 'view=plan&show=all', [1600, 900]],
];

(async () => {
  const browser = await chromium.launch({
    channel: 'chrome',
    args: ['--use-gl=angle', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization'],
  });
  const ctx = await browser.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();

  for (const [name, query, [w, h]] of FRAMES) {
    await page.setViewportSize({ width: w, height: h });
    await page.goto(`${url}?${query}`, { waitUntil: 'load' });
    await page.waitForFunction('window.__ready === true', { timeout: 30000 });
    // The poster is a picture of the vehicle, not a screenshot of the app:
    // the live controls appear once the real thing loads.
    await page.evaluate(() => {
      for (const el of document.querySelectorAll('.panel, .bar, .title, .scrim')) el.style.display = 'none';
    });
    await page.waitForTimeout(1600);
    const file = path.join(outDir, name + '.jpg');
    await page.screenshot({ path: file, type: 'jpeg', quality: 78 });
    console.log('wrote', file);
  }
  await browser.close();
})();
