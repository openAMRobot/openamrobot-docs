#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Segment variant of scripts/render_tour.js: renders frames A to B (inclusive) of the guided tour of
// exploded.html from its render mode (exploded.html?render=1&frame=N&w=W&h=H, window.__renderFrame(n))
// and pipes the PNG frames into ffmpeg. No frame folder is written. Encoder settings are those of
// scripts/render_tour.js (libx264, preset veryfast, yuv420p, no audio) with the CRF of the last full
// render (27) and a closed GOP, so that the segments can be joined with the ffmpeg concat demuxer
// (stream copy). Every segment starts with an IDR frame because it is its own encode.
//
// node render_tour_segment.js <w> <h> <A> <B> <out dir> <base url> [--crf 27] [--budget S] [--tmp DIR] [--hashes FILE]
//   writes <out dir>/seg_<A>_<B>.mp4 (five-digit frame numbers). With --budget S the run stops cleanly
//   after the frame that passes S seconds of wall clock and names the file after the last frame it holds,
//   so a slow run still leaves a complete, shorter segment. --hashes FILE appends "<frame> <sha256 of PNG>".
// Prints one JSON line with the measured numbers (page load seconds, seconds per frame).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

(async () => {
  const t0 = Date.now();
  const args = process.argv.slice(2), opt = {}, pos = [];
  for (let i = 0; i < args.length; i++) if (args[i].startsWith('--')) opt[args[i].slice(2)] = args[++i]; else pos.push(args[i]);
  const [w, h, a, b, outDir, base] = pos, crf = String(opt.crf || 27), budget = +(opt.budget || 0);
  if (!w || !h || a === undefined || b === undefined || !outDir || !base) { console.error('usage: render_tour_segment.js <w> <h> <A> <B> <out dir> <base url>'); process.exit(2); }
  const A = +a; let B = +b;
  const p5 = n => String(n).padStart(5, '0');
  const tmpDir = opt.tmp || outDir, part = path.join(tmpDir, `part_${w}x${h}_${p5(A)}.mp4`);
  fs.mkdirSync(outDir, { recursive: true }); fs.mkdirSync(tmpDir, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  page.setDefaultTimeout(300000);
  const errs = [];
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push(e.message));
  await page.goto(`${base}exploded.html?render=1&frame=${A}&w=${w}&h=${h}`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.__frameReady === true);
  const info = await page.evaluate(() => window.__tour);
  if (A < 0 || A > B || B >= info.frames) { console.error(`bad range ${A}..${B} of ${info.frames}`); await browser.close(); process.exit(2); }
  const tLoad = (Date.now() - t0) / 1000;
  const enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf, '-pix_fmt', 'yuv420p', '-flags', '+cgop', '-an', part];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(info.fps), '-c:v', 'png', '-i', '-', ...enc],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const t1 = Date.now(); let last = A - 1, slowest = 0;
  for (let n = A; n <= B; n++) {
    const tf = Date.now();
    const url = await page.evaluate(k => window.__renderFrame(k), n);
    const buf = Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');
    if (opt.hashes) fs.appendFileSync(opt.hashes, `${n} ${crypto.createHash('sha256').update(buf).digest('hex')}\n`);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    last = n; slowest = Math.max(slowest, Date.now() - tf);
    if (budget && (Date.now() - t0) / 1000 > budget && n < B) { B = n; break; }
  }
  const tRender = (Date.now() - t1) / 1000;
  ff.stdin.end();
  const code = await new Promise(r => ff.on('close', r));
  await Promise.race([browser.close(), new Promise(r => setTimeout(r, 15000))]);
  const frames = last - A + 1, out = path.join(outDir, `seg_${p5(A)}_${p5(last)}.mp4`);
  if (code === 0 && !errs.length && frames > 0) { fs.copyFileSync(part, out); }
  try { fs.unlinkSync(part); } catch (e) { /* nothing to remove */ }
  console.log(JSON.stringify({ w: +w, h: +h, A, B: last, frames, tour_frames: info.frames, fps: info.fps, crf: +crf, load_s: +tLoad.toFixed(1),
    render_s: +tRender.toFixed(1), s_per_frame: +(tRender / Math.max(1, frames)).toFixed(3), slowest_frame_s: +(slowest / 1000).toFixed(2),
    ffmpeg_exit: code, console_errors: errs.length, out: code === 0 && !errs.length ? path.basename(out) : null,
    bytes: code === 0 && !errs.length ? fs.statSync(out).size : 0 }));
  if (errs.length) { console.error('console errors:', errs.slice(0, 5)); process.exit(1); }
  process.exit(code);
})();
