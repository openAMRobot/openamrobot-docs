// CAD model stills of the hardware layer (docs/assets/roadmap/media/hardware/): 1920 x 1080, full look.
// Method of evidence/2026-12-07-roadmap-refresh/render/stills.js: exploded.html render mode, one pose written like a
// tour keyframe (window.__renderKey: frame, az, el, zoom, r, b, c, lift, hide), then the raw 3D canvas (no labels, no
// corner caption, grid lines hidden; the shadow ground stays). The caption line is burned in by stills_caption.py.
// Each still names its configuration: 'A' (A1, the default) or 'B' (Thor option kit, exploded.html?variant=B).
// node stills.js <base url> <out dir> [name filter]
const { chromium } = require('playwright');
const fs = require('fs');
const [base, out, only] = [process.argv[2], process.argv[3], process.argv[4] || ''];
const W = 1920, H = 1080;
const HID = ['cover', 'cover_flange', '@upper', 'lift_base_plate'];
const BODY = ['base_plate', 'cover', 'front_panel', 'rear_panel', 'side_panel', 'hub_motor_wheel', 'castor', 'lift_column', 'adapter_plate', 'arm_profile', 'openarm', 'head_camera', 'getac_tablet'];
const REAR = ['rear_panel', 'cover', 'lift_column', 'hub_motor_wheel'];
const BAY = ['contactors', 'safety_relay', 'distribution_rail', 'breaker_block', 'bms', 'rear_tower'];
const STILLS = [
  ['01_front_three_quarter', 'A', {frame: BODY, az: -38, el: 14, zoom: 0.78}],
  ['02_rear_three_quarter', 'B', {frame: ['rear_panel', 'lift_column', 'thor_option_kit', 'hub_motor_wheel'], az: -152, el: 14, zoom: 1.05}],
  ['03_side', 'A', {frame: BODY, az: -90, el: 4, zoom: 0.92}],
  ['04_top', 'A', {frame: BODY, az: -90, el: 88, zoom: 0.8}],
  ['05_electrical_bay', 'A', {frame: BAY, min_r: 0.18, az: 145, el: 40, zoom: 0.85, hide: HID}],
  ['06_lift_box', 'A', {frame: ['lift_node'], min_r: 0.28, az: -150, el: 16, zoom: 0.72}],
];
const GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
(async () => {
  const b = await chromium.launch({ args: GL }), errs = [];
  fs.mkdirSync(out, { recursive: true });
  const jobs = STILLS.filter(s => s[0].includes(only));
  for (const variant of ['A', 'B']) {
    const mine = jobs.filter(s => s[1] === variant);
    if (!mine.length) continue;
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    p.setDefaultTimeout(600000);
    p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(`${base}exploded.html?render=1&frame=0&w=${W}&h=${H}${variant === 'B' ? '&variant=B' : ''}`, { waitUntil: 'load' });
    await p.waitForFunction(() => window.__frameReady === true);
    await p.evaluate(() => {  // grid lines off for a clean background (the page sets visible on every pose)
      const g = window.__model.root.parent.userData.grid;
      Object.defineProperty(g, 'visible', { get: () => false, set: () => {} });
    });
    for (const [name, , k] of mine) {
      const url = await p.evaluate(k => { window.__renderKey(Object.assign({labels: [], caption: null}, k)); return document.querySelector('#stage canvas').toDataURL('image/png'); }, k);
      fs.writeFileSync(`${out}/${name}.png`, Buffer.from(url.split(',')[1], 'base64'));
      console.log('wrote', name, 'configuration', variant === 'A' ? 'A1' : 'B1');
    }
    await p.close();
  }
  console.log('errors', errs.length, errs.slice(0, 5));
  await b.close();
  if (errs.length) process.exit(1);
})();
