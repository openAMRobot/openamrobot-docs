// Before screenshots of the roadmap pages as they are at main e5f47bb (git archive), desktop 1440 x 900 and mobile 390 x 844.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [base, out, ...jobs] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const j of jobs) {
    const [p, tag] = j.split(':'); const vp = tag === 'mobile' ? { width: 390, height: 844 } : { width: 1440, height: 900 };
    const f = `${out}/${p}_${tag}.jpg`; if (fs.existsSync(f)) continue;
    const page = await browser.newPage({ viewport: vp, deviceScaleFactor: 1 }); const t0 = Date.now();
    try {
      await page.goto(`${base}${p}.html`, { waitUntil: p === 'robot' ? 'domcontentloaded' : 'load', timeout: 240000 });
      await page.waitForTimeout(p === 'robot' ? 150000 : p === 'exploded' ? 9000 : 1500);
      await page.screenshot({ path: f, type: 'jpeg', quality: 72, timeout: 120000 }); console.log('wrote', f, Date.now() - t0, 'ms');
    } catch (e) { console.log('FAIL', p, tag, String(e).slice(0, 150)); }
    await page.close();
  }
  await browser.close();
})();
