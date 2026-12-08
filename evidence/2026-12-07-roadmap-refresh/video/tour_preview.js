#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Preview gate of the tour before the long renders: one reduced frame per tour stop (the keyframes of
// model/exploded.json), taken 0.5 s after the keyframe, from the same render mode as the video frames.
// node tour_preview.js <base url> <out dir> <w> <h>
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const [base, out, w, h] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 }); page.setDefaultTimeout(300000);
  const errs = [];
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push(e.message));
  await page.goto(`${base}exploded.html?render=1&frame=0&w=${w}&h=${h}`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.__frameReady === true);
  const info = await page.evaluate(() => window.__tour);
  const keys = (await (await fetch(`${base}model/exploded.json`)).json()).tour.keys;
  const list = [], t0 = Date.now();
  for (const k of keys) {
    const n = Math.min(info.frames - 1, Math.round((k.t + 0.5) * info.fps));
    const url = await page.evaluate(i => window.__renderFrame(i), n);
    const f = path.join(out, `${String(n).padStart(5, '0')}.png`);
    fs.writeFileSync(f, Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
    list.push({ t: k.t, frame: n, file: path.basename(f) });
  }
  fs.writeFileSync(path.join(out, 'preview.json'), JSON.stringify({ fps: info.fps, frames: info.frames, list }));
  await Promise.race([browser.close(), new Promise(r => setTimeout(r, 15000))]);
  console.log(`preview ${w}x${h}: ${list.length} frames of ${info.frames}, ${((Date.now() - t0) / 1000 / list.length).toFixed(2)} s per frame, console errors ${errs.length}`);
  process.exit(errs.length ? 1 : 0);
})();
