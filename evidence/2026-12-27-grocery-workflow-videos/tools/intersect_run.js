// node intersect_run.js "grocery=A" intersect.js [every nth frame, default 1]
// Like shot.js. The page's grocery.js is served with one added statement that records the positions of the shelf
// products; the file in the repository is not changed. Needs a web server in docs/assets/roadmap on port 8765 (or on the port in PORT).
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [query, script, every = 1] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 640, height: 360 }, deviceScaleFactor: 1 });
  page.setDefaultTimeout(900000);
  page.on('pageerror', e => console.error('[pageerror]', e.message.slice(0, 600)));
  await page.route('**/model/grocery.js*', async route => {
    const r = await route.fetch(); let s = await r.text();
    const a = 'K.stockAt = function (name, x, y, z, yaw) {';
    if (!s.includes(a)) throw new Error('stockAt not found');
    s = s.replace(a, a + ' (K._stock || (K._stock = [])).push({name: name, x: x, y: y, z: z, yaw: yaw || 0});');
    await route.fulfill({ response: r, body: s });
  });
  await page.addInitScript(e => { window.__xEvery = e; }, +every);
  await page.goto(`http://localhost:${process.env.PORT || 8765}/robot.html?render=1&w=640&h=360&fps=24&${query}#nomtx`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__frameReady === true || (window.__grocery && window.__grocery.errors.length));
  const res = await page.evaluate(`(async () => { ${fs.readFileSync(script, 'utf8')} })()`);
  console.log(res);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
