// Stills of the three grocery scenes from free cameras: the scene state of one video frame, seen from another place,
// without the on-screen texts of the video and with the corner caption "OpenAMRobot 2.0, simulation visualization".
// Usage (serve docs/assets/roadmap on port 8765 first; Playwright with Chromium):
//   node stills.js <spec.json> <outdir> [width height] [scene letter]
// spec.json: {"A": {"prefix": "grocery-01-still", "stills": [{"n": 1, "slug": "...", "frame": 270, "cam": [x, y, z, lx, ly, lz, fov]}, ...]}, ...}
//   frame: frame of the scene's video; the still shows the state of that frame (robot, arms, products, staff figure).
//   cam: camera position, look-at point (site frame, metres) and vertical field of view in degrees; or
//   rel: the same seven values with the two points given in the frame of the robot's base (x forward, y left, z up).
// The page function __grocery.still(t, cam) draws the scene at simulation time t from the camera without texts; the
// caption is drawn here in the style of the video's corner caption. Output: JPEG (quality 0.92), one file per still.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [specFile, outdir, w = 1920, h = 1080, only] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8')); fs.mkdirSync(outdir, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const sc of Object.keys(spec)) { if (only && only !== sc) continue;
    const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 }); page.setDefaultTimeout(900000);
    page.on('pageerror', e => console.error('[pageerror]', e.message.slice(0, 400)));
    await page.goto(`http://localhost:${process.env.PORT || 8765}/robot.html?render=1&w=${w}&h=${h}&fps=24&grocery=${sc}#nomtx`, { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => window.__frameReady === true || (window.__grocery && window.__grocery.errors.length));
    for (const s of spec[sc].stills) { if (process.env.ONLY && !process.env.ONLY.split(',').includes(String(s.n))) continue;
      const r = await page.evaluate(async (s) => {
        const K = window.__groceryKit, G = window.__grocery, FPS = 24, tv = (s.frame + .5) / FPS;
        let i = K.shots.length - 1; while (i > 0 && K.shots[i].v0 > tv) i--;
        const sh = K.shots[i], t = sh.t0 + (tv - sh.v0) * sh.speed, b = K.baseAt(t);
        let cam = s.cam;
        if (s.rel) { const q = s.rel, c = Math.cos(b.yaw), n = Math.sin(b.yaw), W = (x, y) => [b.x + c * x - n * y, b.y + n * x + c * y], p = W(q[0], q[1]), l = W(q[3], q[4]); cam = [p[0], p[1], q[2], l[0], l[1], q[5], q[6]]; }
        const img = new Image(); img.src = G.still(t, cam); await img.decode();
        const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; const X = cv.getContext('2d'); X.drawImage(img, 0, 0);
        const u = Math.min(cv.width, cv.height) / 620, text = 'OpenAMRobot 2.0, simulation visualization';
        X.font = '600 ' + 13 * u + 'px "Barlow Semi Condensed", "Arial Narrow", sans-serif';
        const tw = X.measureText(text).width, bw = tw + 22 * u, bh = 26 * u, bx = 16 * u, by = cv.height - bh - 16 * u, rad = 6 * u;
        X.beginPath(); X.moveTo(bx + rad, by); X.arcTo(bx + bw, by, bx + bw, by + bh, rad); X.arcTo(bx + bw, by + bh, bx, by + bh, rad); X.arcTo(bx, by + bh, bx, by, rad); X.arcTo(bx, by, bx + bw, by, rad); X.closePath();
        X.fillStyle = 'rgb(21,46,69)'; X.fill(); X.fillStyle = '#fff'; X.textBaseline = 'middle'; X.textAlign = 'left'; X.fillText(text, bx + 11 * u, by + bh / 2 + .5 * u);
        return { url: cv.toDataURL('image/jpeg', .92), t: +t.toFixed(2), shot: i + 1, base: [+b.x.toFixed(3), +b.y.toFixed(3), +(b.yaw * 180 / Math.PI).toFixed(1)], cam: cam.map(v => +v.toFixed(3)), errors: G.errors.length };
      }, s);
      const name = `${spec[sc].prefix}-${String(s.n).padStart(2, '0')}-${s.slug}.jpg`;
      fs.writeFileSync(path.join(outdir, name), Buffer.from(r.url.slice(r.url.indexOf(',') + 1), 'base64'));
      console.log(JSON.stringify({ scene: sc, file: name, frame: s.frame, sim_time_s: r.t, shot: r.shot, base_x_y_yaw_deg: r.base, camera: r.cam, engine_errors: r.errors }));
    }
    await page.close();
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
