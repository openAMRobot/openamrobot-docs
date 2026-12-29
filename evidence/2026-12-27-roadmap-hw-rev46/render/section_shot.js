// Screenshot of one section of a roadmap page (for the before/after pictures of the pull request).
//   node section_shot.js <base url> <page> <css selector> <out.jpg> <width> [height]
// The section is scrolled to the top of a tall viewport and the viewport is saved (the sticky page header covers
// the first lines of the section).
const { chromium } = require('playwright');
const [base, page, sel, out, width, height] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: Number(width), height: Number(height || 2400) }, deviceScaleFactor: 1 });
  await p.goto(`${base}${page}.html`, { waitUntil: 'load', timeout: 300000 });
  const found = await p.evaluate(s => { const e = document.querySelector(s); if (!e) return false; e.scrollIntoView({ block: 'start' }); return true; }, sel);
  if (!found) { console.log('no element ' + sel); await b.close(); process.exit(1); }
  await p.waitForLoadState('networkidle').catch(() => {});
  await p.evaluate(s => document.querySelector(s).scrollIntoView({ block: 'start' }), sel);
  await p.waitForTimeout(1000);
  await p.screenshot({ path: out, type: 'jpeg', quality: 70 });
  const title = await p.evaluate(s => (document.querySelector(s + ' h2') || {}).textContent || '', sel);
  console.log(JSON.stringify({ page, sel, title }));
  await b.close();
})();
