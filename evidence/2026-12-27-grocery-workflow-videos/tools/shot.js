// dev: node shot.js "<query>" <script.js> <outdir> [w h]   script body: async (ctx) => [{name, url}] or object
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [query, script, outdir, w = 1280, h = 720] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  page.setDefaultTimeout(600000);
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('G:')) console.log('[page]', m.text().slice(0, 600)); });
  page.on('pageerror', e => console.log('[pageerror]', e.message.slice(0, 600)));
  if (process.env.STUB) await page.addInitScript(() => { window.__groceryStart = (G, ctx) => { window.__ctx = ctx; window.__frameReady = true; }; });
  await page.goto(`http://localhost:8765/robot.html?render=1&w=${w}&h=${h}&fps=24&${query}#nomtx`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__frameReady === true || (window.__grocery && window.__grocery.errors.length));
  const res = await page.evaluate(`(async () => { ${fs.readFileSync(script, 'utf8')} })()`);
  fs.mkdirSync(outdir, { recursive: true });
  if (Array.isArray(res)) for (const r of res) { if (r.url) fs.writeFileSync(path.join(outdir, r.name), Buffer.from(r.url.slice(r.url.indexOf(',') + 1), 'base64')); else console.log(JSON.stringify(r)); }
  else console.log(typeof res === 'string' ? res : JSON.stringify(res, null, 1));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
