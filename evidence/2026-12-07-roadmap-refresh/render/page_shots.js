// Page screenshots of the six roadmap pages, desktop 1440 x 900 and mobile 390 x 844 (JPEG q72).
// robot.html runs a continuous WebGL loop that starves the screenshot call under SwiftShader, so for that page
// requestAnimationFrame is cut off after RAF_LIMIT callbacks (the page then holds its last drawn frame).
// node page_shots.js <base url> <out dir> <page:view> ...
const { chromium } = require('playwright');
const fs = require('fs');
const RAF_LIMIT = 6;
(async () => {
  const [base, out, ...jobs] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const j of jobs) {
    const [p, tag] = j.split(':'); const vp = tag === 'mobile' ? { width: 390, height: 844 } : { width: 1440, height: 900 };
    const f = `${out}/${p}_${tag}.jpg`; if (fs.existsSync(f)) continue;
    const page = await browser.newPage({ viewport: vp, deviceScaleFactor: 1 }); const t0 = Date.now();
    const errs = [];
    page.on('pageerror', e => errs.push(String(e).slice(0, 160)));
    try {
      if (p === 'robot') await page.addInitScript(n => {
        const raf = window.requestAnimationFrame.bind(window); let k = 0; window.__rafCount = () => k;
        window.requestAnimationFrame = cb => (k++ < n ? raf(cb) : 0);
      }, RAF_LIMIT);
      await page.goto(`${base}${p}.html`, { waitUntil: p === 'robot' ? 'domcontentloaded' : 'load', timeout: 240000 });
      if (p === 'robot') await page.waitForFunction(n => window.__rafCount && window.__rafCount() > n, RAF_LIMIT, { timeout: 200000, polling: 1000 });
      await page.waitForTimeout(p === 'robot' ? 4000 : p === 'exploded' ? 9000 : 1500);
      await page.screenshot({ path: f, type: 'jpeg', quality: 72, timeout: 120000 });
      console.log('wrote', f, Date.now() - t0, 'ms', errs.length ? JSON.stringify(errs) : '');
    } catch (e) { console.log('FAIL', p, tag, Date.now() - t0, 'ms', String(e).slice(0, 200)); }
    await page.close();
  }
  await browser.close();
})();
