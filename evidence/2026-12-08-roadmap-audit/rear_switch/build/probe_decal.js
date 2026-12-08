// Boxes of the decal planes drawn by M.build(THREE, {fittings: true}) (robot page), root frame, mm. node probe_decal.js <base url>
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), errs = [];
  const p = await b.newPage({ viewport: { width: 640, height: 360 }, deviceScaleFactor: 1 }); p.setDefaultTimeout(300000);
  p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${process.argv[2]}exploded.html?render=1&frame=0&w=640&h=360`, { waitUntil: 'load' });
  await p.waitForFunction(() => window.__frameReady === true);
  const out = await p.evaluate(() => {
    const T = window.THREE, R = window.OAMR_MODEL.build(T, {fittings: true}); R.root.updateWorldMatrix(true, true);
    const res = [];
    R.root.traverse(m => {
      if (!m.isMesh || !m.geometry || m.geometry.type !== 'PlaneGeometry' || !m.material || !m.material.map) return;
      const a = m.geometry.attributes.position, uv = m.geometry.attributes.uv, pts = [];
      for (let i = 0; i < a.count; i++) { const v = new T.Vector3(a.getX(i), a.getY(i), a.getZ(i)).applyMatrix4(m.matrixWorld); pts.push([Math.round(v.x * 1e4) / 10, Math.round(v.y * 1e4) / 10, Math.round(v.z * 1e4) / 10, uv.getX(i), uv.getY(i)]); }
      res.push(pts);
    });
    return res;
  });
  for (const pts of out) console.log(JSON.stringify(pts));
  console.log('errors', errs.length, errs.slice(0, 3));
  await b.close();
})();
