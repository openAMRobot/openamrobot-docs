// SPDX-License-Identifier: MIT
// Browser check of the built site with the installed Edge (it plays H.264, the headless shell of Playwright does not).
// Method of evidence/2026-12-27-roadmap-hw-rev46/render/page_check.js. For each page and width: HTTP status, console and
// page errors, failed requests, horizontal scroll, broken pictures; for robot.html and exploded.html whether the 3D model
// loaded; for every video whether it plays (muted, from its own controls source, current time moves). For hardware.html whether
// the link in the box under the title leads to the section of the current hardware. At the end the guided tour of exploded.html:
// it runs in real time and is paused at the seconds of TOUR; the caption must be the one of model/exploded.json for that second.
// node page_check.js <base url> <out dir> <tag> <width>x<height>[,...] [name=path ...]   one JSON line per page and width
const { chromium } = require('playwright');
const fs = require('fs');
const RAF_LIMIT = 6, TOUR = [47.5, 52, 61, 67, 72.5, 77];
const PAGES = ['robot=assets/roadmap/robot.html', 'exploded=assets/roadmap/exploded.html', 'hardware=assets/roadmap/hardware.html', 'progress=assets/roadmap/progress.html',
  'architecture=assets/roadmap/architecture.html', 'overview=assets/roadmap/index.html', 'roadmap=reference/openamrobot-2/roadmap/', 'electronics=reference/openamrobot-2/electronics-and-wiring/'];
(async () => {
  const [base, out, tag, sizes, ...named] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ channel: process.env.CHANNEL || 'msedge', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  let bad = 0;
  for (const item of (named.length ? named.filter(n => n !== 'tour') : PAGES)) for (const sz of sizes.split(',')) {
    const [p, path] = item.split('='), [w, h] = sz.split('x').map(Number);
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    const errs = [], failed = [], r = { page: p, width: w, tag };
    page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
    page.on('console', m => { if (m.type() === 'error' && !/\/favicon\.ico/.test(m.location().url)) errs.push((m.text() + ' ' + m.location().url).slice(0, 260)); });   // the browser asks for /favicon.ico by itself
    page.on('requestfailed', q => { const f = q.failure(); if (!(f && /ERR_ABORTED/.test(f.errorText) && /\.mp4/.test(q.url()))) failed.push(q.url().slice(0, 160)); });
    page.on('response', q => { if (q.status() >= 400) (r.missing = r.missing || []).push(q.status() + ' ' + q.url().slice(0, 160)); });
    try {
      if (p === 'robot') await page.addInitScript(n => {   // the endless WebGL loop starves the screenshot in software rendering
        const raf = window.requestAnimationFrame.bind(window); let k = 0; window.__rafCount = () => k;
        window.requestAnimationFrame = cb => (k++ < n ? raf(cb) : 0);
      }, RAF_LIMIT);
      const resp = await page.goto(base + path, { waitUntil: p === 'robot' ? 'domcontentloaded' : 'load', timeout: 300000 });
      r.status = resp.status();
      if (p === 'robot') await page.waitForFunction(n => window.__rafCount && window.__rafCount() > n, RAF_LIMIT, { timeout: 300000, polling: 1000 });
      await page.waitForTimeout(p === 'robot' ? 4000 : p === 'exploded' ? 9000 : 1500);
      if (p === 'electronics') {   // lazy pictures: scroll through the page once, note the weight above the fold first
        r.kb_first_view = Math.round(await page.evaluate(() => performance.getEntriesByType('resource').filter(e => /rev46-issue7/.test(e.name)).reduce((s, e) => s + (e.encodedBodySize || 0), 0)) / 1000);
        const height = await page.evaluate(() => document.documentElement.scrollHeight);
        for (let y = 0; y < height; y += h) { await page.evaluate(v => window.scrollTo(0, v), y); await page.waitForTimeout(150); }
        await page.waitForTimeout(800); await page.evaluate(() => window.scrollTo(0, 0));
      }
      Object.assign(r, await page.evaluate(() => {
        const d = document.documentElement, c = document.querySelector('canvas'), m = window.__model || window.OAMR_MODEL || null;
        let gl = false; try { gl = !!(c && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { gl = !!c; }
        const im = Array.from(document.images).filter(i => i.getAttribute('src'));
        return { hscroll: d.scrollWidth > d.clientWidth + 1, scrollWidth: d.scrollWidth, webgl: gl, model: !!m, images: im.length, images_broken: im.filter(i => i.complete && i.naturalWidth === 0).length,
                 videos: document.querySelectorAll('video').length };
      }));
      await page.screenshot({ path: `${out}/${tag}_${p}_${w}.jpg`, type: 'jpeg', quality: 72, timeout: 180000 });
      if (p === 'hardware') r.link_to_current = await page.evaluate(async () => {
        const link = document.querySelector('p.banner a[href="#rev46"]'), s = document.getElementById('rev46');
        if (!link || !s) return 'missing';
        const box = link.getBoundingClientRect().top, d = document.documentElement;
        link.click(); let y = NaN;
        for (let k = 0; k < 50; k++) { await new Promise(t => setTimeout(t, 200)); const z = s.getBoundingClientRect().top; if (Math.abs(z - y) < 1) break; y = z; }
        y = Math.round(s.getBoundingClientRect().top); window.scrollTo(0, 0);
        return (box < d.clientHeight && Math.abs(y) < d.clientHeight / 2 ? 'ok' : 'wrong') + ': box at ' + Math.round(box) + ' px, section at ' + y + ' px after the click';
      });
      if (r.videos) r.videos_play = await page.evaluate(async () => {
        let n = 0;
        for (const v of document.querySelectorAll('video')) {
          v.muted = true; v.preload = 'auto';
          try { await v.play(); } catch (e) { continue; }
          for (let k = 0; k < 100 && v.currentTime < 0.2; k++) await new Promise(t => setTimeout(t, 200));
          if (v.currentTime >= 0.2) n++;
          v.pause(); v.removeAttribute('src'); v.querySelectorAll('source').forEach(s => s.remove()); v.load();
        }
        return n;
      });
    } catch (e) { r.fail = String(e).slice(0, 200); }
    r.console_errors = errs; r.failed_requests = failed;
    r.ok = !r.fail && r.status === 200 && !errs.length && !failed.length && r.hscroll === false && !r.images_broken
      && (!['robot', 'exploded'].includes(p) || (r.webgl && r.model)) && (!r.videos || r.videos_play === r.videos)
      && (p !== 'hardware' || /^ok/.test(r.link_to_current));
    if (!r.ok) bad++;
    console.log(JSON.stringify(r));
    await page.close();
  }
  if (!named.length || named.includes('tour')) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 }), errs = [];
    page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
    page.on('console', m => { if (m.type() === 'error' && !/\/favicon\.ico/.test(m.location().url)) errs.push(m.text().slice(0, 200)); });
    await page.addInitScript(() => {   // a picture is taken while no frame is drawn: the endless loop starves the screenshot in software rendering
      const raf = window.requestAnimationFrame.bind(window); let held = null;
      window.requestAnimationFrame = cb => held ? (held.push(cb), 0) : raf(cb);
      window.__hold = on => { if (on) held = held || []; else { const h = held || []; held = null; h.forEach(cb => raf(cb)); } };
    });
    let good = 0;
    try {
      await page.goto(base + 'assets/roadmap/exploded.html', { waitUntil: 'load', timeout: 300000 });
      await page.waitForFunction(() => { const b = document.getElementById('b-tour'); return b && !b.disabled; }, null, { timeout: 120000 });
      await page.waitForTimeout(5000);
      const keys = await page.evaluate(async () => (await (await fetch('model/exploded.json')).json()).tour.keys.filter(k => k.caption).map(k => [k.t, k.caption]));
      await page.evaluate(() => { window.__t0 = performance.now(); document.getElementById('b-tour').click(); });
      for (const t of TOUR) {
        const seen = await page.evaluate(ms => new Promise(done => {
          const tick = () => {
            if (performance.now() < window.__t0 + ms) return setTimeout(tick, 15);
            document.getElementById('b-pause').click(); window.__stopped = performance.now();
            setTimeout(() => { window.__hold(true); setTimeout(() => done(document.getElementById('cap').textContent), 300); }, 2500);   // the frame of the stop is drawn first
          };
          tick();
        }), t * 1000);
        await page.screenshot({ path: `${out}/${tag}_tour${Math.floor(t)}_1280.jpg`, type: 'jpeg', quality: 72, timeout: 180000 });
        const want = keys.filter(k => k[0] <= t).pop()[1], ok = seen === want;
        good += ok;
        console.log('tour ' + JSON.stringify({ t, ok, caption: seen, ...(ok ? {} : { want }) }));
        await page.evaluate(() => { window.__hold(false); window.__t0 += performance.now() - window.__stopped; document.getElementById('b-pause').click(); });
      }
    } catch (e) { errs.push(String(e).slice(0, 200)); }
    console.log(`tour: ${good} of ${TOUR.length} captions as in exploded.json for their second, ${errs.length} console errors${errs.length ? ' ' + JSON.stringify(errs) : ''}`);
    if (good !== TOUR.length || errs.length) bad++;
    await page.close();
  }
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
