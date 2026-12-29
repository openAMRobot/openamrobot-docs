// The no-WebGL picture of exploded.html (model/exploded-static.png) from its render mode: the raw 3D canvas of frame 0
// at 960 x 720 (no labels, no caption). Method of evidence/2026-12-07-roadmap-refresh/render/exploded_stills.js; the
// tour posters are not rendered here (they belong to the tour videos, which are not rendered again).
// node exploded_static.js <base url> <out png>
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [base, out] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 960, height: 720}, deviceScaleFactor: 1}); p.setDefaultTimeout(600000);
  const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(`${base}exploded.html?render=1&frame=0&w=960&h=720`, {waitUntil: 'load'});
  await p.waitForFunction(() => window.__frameReady === true);
  const url = await p.evaluate(() => { window.__renderFrame(0); return document.querySelector('#stage canvas').toDataURL('image/png'); });
  fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64'));
  console.log('wrote', out, 'errors', errs.length, errs.slice(0, 5));
  await b.close();
  if (errs.length) process.exit(1);
})();
