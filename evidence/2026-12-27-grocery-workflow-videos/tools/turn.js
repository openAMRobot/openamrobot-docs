// turn check: swept radius of the robot with arms and load during every turn on the spot, against the free radius of the site.
// The swept radius is the largest horizontal distance of any visible mesh corner of the robot (base, lift, head, arms, grippers,
// totes, risers, carrier) and of any carried object from the turn centre (the robot origin, midpoint of the drive axle).
const K = window.__groceryKit, T = K.T, st = window.__store, robot = K.robot;
const last = st.shots.filter(s => !s.card).pop(), tEnd = last.t0 + last.dur * last.speed, dt = 0.05;
const v = new T.Vector3(), box = new T.Box3();
function vis(o) { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; }
function label(o) { for (let p = o; p; p = p.parent) if (p.name) return p.name; return 'mesh'; }
function radius(root, c, best, tag) {
  root.traverse(o => {
    if (!o.isMesh || !o.geometry || !vis(o)) return;
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
    const b = o.geometry.boundingBox;
    for (let i = 0; i < 8; i++) {
      v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(o.matrixWorld);
      const r = Math.hypot(v.x - c.x, v.y - c.y);
      if (r > best.r) { best.r = r; best.by = tag || label(o); best.z = v.z; }
    }
  });
}
function free(c, t) {
  let best = {d: 1e9, to: ''};
  K.colliders.forEach(k => {
    if ((k.until !== undefined && t > k.until) || (k.from !== undefined && t < k.from)) return;
    const dx = Math.max(k.box.min.x - c.x, 0, c.x - k.box.max.x), dy = Math.max(k.box.min.y - c.y, 0, c.y - k.box.max.y), d = Math.hypot(dx, dy);
    if (d < best.d) best = {d: d, to: k.name};
  });
  return best;
}
function under(o, root) { for (let p = o; p; p = p.parent) if (p === root) return true; return false; }
function onRobot(it, t, depth) {  // the object is on the robot or in a gripper, directly or inside another carried object (a product in a tote)
  const s = it.st; let i = s.length - 1; while (i > 0 && s[i].t > t) i--;
  const par = s[i].parent;
  if (par === 'world') return false;
  if (typeof par === 'string') return ['base', 'lift', 'L', 'R'].indexOf(par) >= 0;
  if (under(par, robot.g)) return true;
  const host = K.items.find(o => o !== it && under(par, o.obj));
  return !!host && depth < 4 && onRobot(host, t, depth + 1);
}
const turns = []; let cur = null;
for (let t = 0; t < tEnd; t += dt) {
  const a = K.baseAt(t), b = K.baseAt(t + dt), turning = Math.abs(b.yaw - a.yaw) > 1e-5 && Math.hypot(b.x - a.x, b.y - a.y) < 1e-4;
  if (!turning) { if (cur) { cur.t1 = +t.toFixed(2); cur.yaw1 = Math.round(a.yaw * 180 / Math.PI); turns.push(cur); cur = null; } continue; }
  K.applyState(t);
  if (!cur) cur = {t0: +t.toFixed(2), x: +a.x.toFixed(3), y: +a.y.toFixed(3), yaw0: Math.round(a.yaw * 180 / Math.PI), swept: {r: 0}, free: {d: 1e9}};
  const best = {r: 0, by: '', z: 0};
  radius(robot.g, a, best);
  K.items.forEach(it => { if (onRobot(it, t, 0)) radius(it.obj, a, best, 'carried: ' + (it.meta && it.meta.name || it.name || 'item')); });
  if (best.r > cur.swept.r) cur.swept = {r: best.r, by: best.by, z: best.z, t: +t.toFixed(2)};
  const f = free(a, t);
  if (f.d < cur.free.d) cur.free = f;
}
return JSON.stringify({scene: st.scene, sample_s: dt, turns: turns.map(u => ({t0: u.t0, t1: u.t1, at: [u.x, u.y], yaw_deg: [u.yaw0, u.yaw1], swept_radius_m: +u.swept.r.toFixed(3), widest_part: u.swept.by, widest_at_height_m: +u.swept.z.toFixed(2), free_radius_m: +u.free.d.toFixed(3), nearest: u.free.to, margin_m: +(u.free.d - u.swept.r).toFixed(3)}))}, null, 1);
