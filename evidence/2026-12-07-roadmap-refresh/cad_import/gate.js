// Gate: one assembled view from the roadmap viewer (exploded.html render mode) and the same view rendered directly from the CAD meshes.
// node gate.js <viewer base url> <direct base url> <out dir>
const { chromium } = require('playwright');
const fs = require('fs');
const [vb, db, out] = process.argv.slice(2);
const GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
const W = 1280, H = 720;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: GL }); const errs = [];
  const t0 = Date.now();
  if (vb !== '-') {
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 }); p.setDefaultTimeout(900000);
    p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(`${vb}exploded.html?render=1&frame=0&w=${W}&h=${H}`, { waitUntil: 'load' });
    await p.waitForFunction(() => window.__frameReady === true);
    console.log('viewer ready', Date.now() - t0, 'ms');
    const BODY = ['base_plate', 'cover', 'front_panel', 'rear_panel', 'side_panel', 'hub_motor_wheel', 'castor', 'lift_column', 'adapter_plate', 'arm_profile', 'openarm', 'head_camera', 'getac_tablet'];
    for (const [name, k] of [['viewer_front_three_quarter', { frame: BODY, az: -38, el: 14, zoom: 1.0 }], ['viewer_rear_three_quarter', { frame: BODY, az: 148, el: 14, zoom: 1.0 }]]) {
      const url = await p.evaluate(k => { window.__renderKey(Object.assign({ labels: [], caption: null }, k)); return document.querySelector('#stage canvas').toDataURL('image/png'); }, k);
      fs.writeFileSync(`${out}/${name}.png`, Buffer.from(url.split(',')[1], 'base64')); console.log('wrote', name, Date.now() - t0, 'ms');
    }
    await p.close();
  }
  if (db !== '-') {
    for (const [name, az] of [['cad_front_three_quarter', 38], ['cad_rear_three_quarter', 212]]) {
      const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 }); p.setDefaultTimeout(900000);
      p.on('pageerror', e => errs.push(String(e)));
      await p.goto(`${db}index.html?w=${W}&h=${H}&az=${az}&el=14&d=3.3`, { waitUntil: 'load', timeout: 60000 });
      await p.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
      await p.screenshot({ path: `${out}/${name}.png` }); console.log('wrote', name, Date.now() - t0, 'ms');
      await p.close();
    }
  }
  console.log('errors', errs.length, errs.slice(0, 5));
  await b.close();
})();
