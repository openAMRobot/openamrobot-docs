// Headless check and screenshots of roadmap pages at given widths.
// For each page and width: console errors, page errors, failed requests, horizontal scroll (document wider than the
// viewport), and for robot.html and exploded.html whether the 3D model loaded (the shared model object and a WebGL canvas; exploded.html also reports its mesh count).
// robot.html runs a continuous WebGL loop that starves the screenshot call under SwiftShader, so requestAnimationFrame
// is cut off after RAF_LIMIT callbacks for that page (method of evidence/2026-12-07-roadmap-refresh/render/page_shots.js).
// node page_check.js <base url> <out dir> <tag> <width>x<height>[,...] <page>...     writes <tag>_<page>_<width>.jpg and prints one JSON line per check
const { chromium } = require('playwright');
const fs = require('fs');
const RAF_LIMIT = 6;
(async () => {
  const [base, out, tag, sizes, ...pages] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  let bad = 0;
  for (const p of pages) for (const sz of sizes.split(',')) {
    const [w, h] = sz.split('x').map(Number);
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    const errs = [], failed = [];
    page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
    page.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 200)); });
    page.on('requestfailed', r => failed.push(r.url().slice(0, 160)));
    const r = { page: p, width: w, tag };
    try {
      if (p === 'robot') await page.addInitScript(n => {
        const raf = window.requestAnimationFrame.bind(window); let k = 0; window.__rafCount = () => k;
        window.requestAnimationFrame = cb => (k++ < n ? raf(cb) : 0);
      }, RAF_LIMIT);
      const resp = await page.goto(`${base}${p}.html`, { waitUntil: p === 'robot' ? 'domcontentloaded' : 'load', timeout: 300000 });
      r.status = resp.status();
      if (p === 'robot') await page.waitForFunction(n => window.__rafCount && window.__rafCount() > n, RAF_LIMIT, { timeout: 300000, polling: 1000 });
      await page.waitForTimeout(p === 'robot' ? 4000 : p === 'exploded' ? 9000 : 1500);
      Object.assign(r, await page.evaluate(() => {
        const d = document.documentElement, c = document.querySelector('canvas');
        const m = window.__model || window.OAMR_MODEL || null;
        let meshes = 0; try { const root = window.__model && window.__model.root; if (root) root.traverse(o => { if (o.isMesh) meshes++; }); } catch (e) {}
        let gl = false; try { gl = !!(c && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { gl = !!c; }
        return { scrollWidth: d.scrollWidth, clientWidth: d.clientWidth, hscroll: d.scrollWidth > d.clientWidth + 1,
                 canvas: !!c, webgl: gl, model: !!m, meshes, images_broken: Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src')).length };
      }));
      await page.screenshot({ path: `${out}/${tag}_${p}_${w}.jpg`, type: 'jpeg', quality: 72, timeout: 180000 });
    } catch (e) { r.fail = String(e).slice(0, 200); }
    r.console_errors = errs; r.failed_requests = failed;
    const model_ok = !['robot', 'exploded'].includes(p) || (r.canvas && r.webgl && r.model);
    r.ok = !r.fail && r.status === 200 && !errs.length && !failed.length && r.hscroll === false && model_ok;
    if (!r.ok) bad++;
    console.log(JSON.stringify(r));
    await page.close();
  }
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
