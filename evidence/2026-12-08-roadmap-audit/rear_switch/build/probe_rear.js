// Rear views of the model: node probe_rear.js <base url> <out dir> <prefix> [filter]
const { chromium } = require('playwright');
const fs = require('fs');
const [base, out, prefix] = [process.argv[2], process.argv[3], process.argv[4]];
const W = 1280, H = 720;
const VIEWS = [
  ['rear_assembled', {frame: ['rear_panel', 'cover', 'castor'], az: 180, el: 4, zoom: 1.5}],
  ['rear34_assembled', {frame: ['rear_panel', 'cover', 'castor'], az: 150, el: 16, zoom: 1.3}],
  ['rear_exploded', {frame: ['rear_panel', 'cover', 'base_plate', 'castor'], az: 180, el: 8, r: 1, zoom: 0.9}],
  ['rear34_exploded', {frame: ['rear_panel', 'cover', 'base_plate', 'castor'], az: 150, el: 18, r: 1, zoom: 0.9}],
  ['rear34_open_base', {frame: 'base', az: 150, el: 24, b: 1, zoom: 1.0}],
];
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), errs = [];
  fs.mkdirSync(out, { recursive: true });
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  p.setDefaultTimeout(420000);
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(`${base}exploded.html?render=1&frame=0&w=${W}&h=${H}`, { waitUntil: 'load' });
  await p.waitForFunction(() => window.__frameReady === true);
  await p.evaluate(() => { const g = window.__model.root.parent.userData.grid; Object.defineProperty(g, 'visible', { get: () => false, set: () => {} }); });
  const only = process.argv[5] || '';
  for (const [name, k] of VIEWS.filter(v => v[0].includes(only))) {
    const url = await p.evaluate(k => { window.__renderKey(Object.assign({labels: [], caption: null}, k)); return document.querySelector('#stage canvas').toDataURL('image/jpeg', 0.88); }, k);
    fs.writeFileSync(`${out}/${prefix}_${name}.jpg`, Buffer.from(url.split(',')[1], 'base64'));
    console.log('wrote', name);
  }
  const boxes = await p.evaluate(() => {
    window.__renderKey({frame: 'robot', az: -40, el: 18, labels: [], caption: null});
    const M = window.__model, out = {};
    const bx = o => { let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; o.updateWorldMatrix(true, true);
      o.traverse(m => { if (!m.isMesh || !m.geometry || !m.geometry.attributes.position) return; const a = m.geometry.attributes.position, e = m.matrixWorld.elements;
        for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i), z = a.getZ(i);
          const w = [e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]];
          for (let k = 0; k < 3; k++) { if (w[k] < lo[k]) lo[k] = w[k]; if (w[k] > hi[k]) hi[k] = w[k]; } } });
      return [lo.map(v => Math.round(v * 1e4) / 10), hi.map(v => Math.round(v * 1e4) / 10)]; };
    for (const id in M.parts) out[id] = M.parts[id].map(g => bx(g));
    return out;
  });
  fs.writeFileSync(`${out}/${prefix}_boxes.json`, JSON.stringify(boxes));
  console.log('errors', errs.length, errs.slice(0, 5));
  await b.close();
})();
