#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Poster frames of the two tour videos: frame 780 (26 s, opened base) of the tour, composited with labels and
// caption, at 1920 x 1080 and 1080 x 1350, as evidence/2026-12-07-roadmap-refresh/render/exploded_stills.js does
// (same render mode, same frame). Palette reduction is done after (pictures.py poster <png> <out> 192).
// node poster_frames.js <base url> <out dir>
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [base, out] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const [w, h, name, frame] of [[1920, 1080, 'openamrobot-2-tour-1080p-poster.png', 780], [1080, 1350, 'openamrobot-2-tour-1080x1350-poster.png', 780]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 }); p.setDefaultTimeout(300000);
    await p.goto(`${base}exploded.html?render=1&frame=0&w=${w}&h=${h}`, { waitUntil: 'load' });
    await p.waitForFunction(() => window.__frameReady === true);
    const url = await p.evaluate(n => window.__renderFrame(n), frame);
    fs.writeFileSync(`${out}/${name}`, Buffer.from(url.split(',')[1], 'base64'));
    console.log(name, 'frame', frame);
    await p.close();
  }
  await Promise.race([b.close(), new Promise(r => setTimeout(r, 10000))]); process.exit(0);
})();
