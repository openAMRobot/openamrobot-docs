#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Probe of the dark-store video render (scripts/render_store.js) in this environment: opens the same render-mode
// page with the settings of the last store render (1920 x 1080, 24 fps, speed 7.5, cam auto), measures the time
// until the page is ready and the time of single frames through window.__renderFrame, and stops.
// node store_probe.js <base url> <out png> [ready timeout s] [frames, comma separated]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [base, out, ready = '400', list = '0'] = process.argv.slice(2), t0 = Date.now(), el = () => +((Date.now() - t0) / 1000).toFixed(1);
  const res = { page: 'robot.html?render=1&w=1920&h=1080&fps=24&speed=7.5&cam=auto#nomtx' };
  const done = code => { console.log(JSON.stringify(res)); process.exit(code); };
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 }); page.setDefaultTimeout(1800000);
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto(base + res.page, { waitUntil: 'domcontentloaded' });
  res.dom_s = el();
  try { await page.waitForFunction(() => window.__frameReady === true, null, { timeout: +ready * 1000 }); }
  catch (e) { res.ready = false; res.waited_s = el(); res.errors = errs.slice(0, 3); done(3); }
  res.ready = true; res.ready_s = el();
  res.store = await page.evaluate(() => { const s = window.__store || {}; return { frames: s.frames, T: s.T }; });
  res.frames = [];
  for (const n of list.split(',').map(Number)) {
    const t1 = Date.now();
    const url = await page.evaluate(i => window.__renderFrame(i), n);
    res.frames.push({ frame: n, s: +((Date.now() - t1) / 1000).toFixed(1), png_bytes: Math.round(url.length * 0.75) });
    if (out) fs.writeFileSync(out, Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
    console.error(JSON.stringify(res));
  }
  res.errors = errs.slice(0, 3);
  await Promise.race([browser.close(), new Promise(r => setTimeout(r, 10000))]);
  done(0);
})();
