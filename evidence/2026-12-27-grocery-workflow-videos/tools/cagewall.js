// Scene B: arms and cases against the drawn parts that are not boxes of the checks: the wire walls of the roll cage and
// the uprights of the shelf (page side; run with intersect_run.js). It reads the scene and changes nothing.
// The walls of the roll cage are drawn as bars and are not boxes of the collision check or of intersect.js (only the base
// and the two levels are). Here each wall (left, right, back; the front is open) is one rectangle in its middle plane,
// from the base to the top, widened by half a bar (6 mm). Counted as a contact: an edge of a triangle of an arm mesh that
// crosses the rectangle (its depth: how far the mesh reaches past the middle plane of the wall, to the outside of the cage),
// and the box of a case (in the hands or on the carrier) that reaches through it. Also given: the
// smallest distance of any arm vertex to a wall rectangle, less half a bar (vertices only, so the real distance can be a
// little smaller between vertices).
// Shelf uprights: they stand at the back of the shelf, 50 mm deep in front of the back panel, at the ends of the bays.
// Given: how deep any arm vertex reaches into the shelf while the robot stands at it, against the front face of the uprights
// (taken as one plane along the whole shelf, which is stricter than the uprights themselves).
const K = window.__groceryKit, T = K.T, robot = K.robot, FPS = 24, EVERY = window.__xEvery || 1;
const V = (x, y, z) => new T.Vector3(x, y, z);
const cb = K.colliders.find(c => c.name === 'roll cage').box, Z0 = .19, Z1 = 1.7, HB = .006;
// wall: axis index of the normal (0 = x, 1 = y), plane position, range on the other horizontal axis
// sg: the side of the plane that is outside the cage
const WALLS = [{name: 'left wall', ax: 0, p: cb.min.x, a: cb.min.y, b: cb.max.y, sg: -1}, {name: 'right wall', ax: 0, p: cb.max.x, a: cb.min.y, b: cb.max.y, sg: 1}, {name: 'back wall', ax: 1, p: cb.max.y, a: cb.min.x, b: cb.max.x, sg: 1}];
const ARM = [];
['left', 'right'].forEach(s => { const A = robot.arm[s], map = new Map();
  A.gLinks.forEach((g, i) => g.traverse(o => { if (o.isMesh) map.set(o, 'link ' + (i + 1)); }));
  A.fingers.forEach((f, i) => f.g.traverse(o => { if (o.isMesh) map.set(o, 'finger ' + (i + 1)); }));
  map.forEach((part, me) => { const g = me.geometry, pos = g.attributes.position, idx = g.index, pts = [], tri = [];
    for (let i = 0; i < pos.count; i++) pts.push(V().fromBufferAttribute(pos, i));
    const m = idx ? idx.count : pos.count; for (let i = 0; i < m; i += 3) tri.push(idx ? [idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)] : [i, i + 1, i + 2]);
    ARM.push({me: me, name: s + ' ' + part, pts: pts, tri: tri}); }); });
const comp = (v, i) => i === 0 ? v.x : i === 1 ? v.y : v.z;
function test(a) {  // a: arm mesh; returns per wall whether an edge crosses it, how far the mesh then reaches past the middle plane of the wall, and the smallest vertex distance
  const w = a.pts.map(p => p.clone().applyMatrix4(a.me.matrixWorld)), res = [];
  WALLS.forEach(W => { const o = 1 - W.ax; let cross = 0, dmin = 9, hit = false;
    const s = w.map(p => comp(p, W.ax) - W.p);
    for (let i = 0; i < w.length; i++) { const p = w[i], u = comp(p, o), du = Math.max(W.a - u, 0, u - W.b), dz = Math.max(Z0 - p.z, 0, p.z - Z1), d = Math.hypot(s[i], du, dz); if (d < dmin) dmin = d;
      if (du <= HB && dz === 0 && s[i] * W.sg > cross) cross = s[i] * W.sg; }
    for (const t of a.tri) for (let e = 0; e < 3; e++) { const i = t[e], j = t[(e + 1) % 3]; if (s[i] * s[j] >= 0) continue;
      const k = s[i] / (s[i] - s[j]), u = comp(w[i], o) + (comp(w[j], o) - comp(w[i], o)) * k, z = w[i].z + (w[j].z - w[i].z) * k;
      if (u < W.a - HB || u > W.b + HB || z < Z0 || z > Z1) continue;
      hit = true; }
    res.push({wall: W.name, cross: hit ? Math.max(cross, 1e-4) : 0, dmin: dmin - HB}); });
  return res;
}
function boxCorners(m, size) { const c = []; for (const sx of [-.5, .5]) for (const sy of [-.5, .5]) for (const sz of [0, 1]) c.push(V(sx * size[0], sy * size[1], sz * size[2]).applyMatrix4(m)); return c; }
const out = {frames: 0, hits: [], near: {}}, n = Math.round(K.duration * FPS), shots = K.shots;
// the shelf the robot works at: the back panel in front of the robot at the mark 'atShelf' (the robot faces +x there)
// (the shelf whose boards are the nearest in front of the base; the shelf behind it stands back to back with it)
const bs = K.baseAt(K.marks.atShelf), brd = K.colliders.filter(c => / shelf at /.test(c.name) && c.box.min.y < bs.y && c.box.max.y > bs.y && c.box.min.x > bs.x).sort((a, b) => a.box.min.x - b.box.min.x)[0];
const bp = K.colliders.find(c => c.name === brd.name.replace(/ shelf at .*$/, '') + ' back panel');
const up = {x: bp.box.min.x - .05, deepest: -9, f: -1, frames: 0}, vv = V();
for (let f = 0; f < n; f += EVERY) {
  const tv = f / FPS; let si = shots.length - 1; while (si > 0 && shots[si].v0 > tv) si--;
  const sh = shots[si]; if (sh.card) continue;
  const t = sh.t0 + (tv - sh.v0) * sh.speed, b = K.applyState(t);
  if (t >= K.marks.atShelf - 3 && t <= K.marks.verified + 1) { robot.g.updateMatrixWorld(true); up.frames++; ARM.forEach(a => { for (const p of a.pts) { vv.copy(p).applyMatrix4(a.me.matrixWorld); if (vv.x > up.deepest) { up.deepest = vv.x; up.f = f; } } }); }
  if (b.x < cb.min.x - 1.4 || b.x > cb.max.x + 1.4 || b.y < cb.min.y - 1.4 || b.y > cb.max.y + 1.4) continue;
  robot.g.updateMatrixWorld(true); out.frames++;
  ARM.forEach(a => test(a).forEach(r => { const k = a.name + ' / ' + r.wall;
    if (r.cross > 0) out.hits.push({f: f, shot: si, pair: k, mm: +(r.cross * 1000).toFixed(1)});
    const q = out.near[k]; if (!q || r.dmin < q[0]) out.near[k] = [r.dmin, f]; }));
  K.items.forEach(it => { if (!it.size || it.meta.kind !== 'case' || it.obj.visible === false) return; const st = it.st.filter(s => s.t <= t).pop(); if (!st || !(st.parent === 'L' || st.parent === 'R' || st.parent === 'LR' || st.parent === 'base')) return;
    it.obj.updateWorldMatrix(true, false); const c = boxCorners(it.obj.matrixWorld, it.size);
    WALLS.forEach(W => { const o = 1 - W.ax, s = c.map(p => comp(p, W.ax) - W.p), lo = Math.min(...s), hi = Math.max(...s), u0 = Math.min(...c.map(p => comp(p, o))), u1 = Math.max(...c.map(p => comp(p, o))), z0 = Math.min(...c.map(p => p.z)), z1 = Math.max(...c.map(p => p.z));
      const k = 'case ' + (it.meta.name || '') + ' (' + st.parent + ') / ' + W.name, inRange = u1 > W.a - HB && u0 < W.b + HB && z1 > Z0 && z0 < Z1;
      if (inRange && lo < -HB && hi > HB) out.hits.push({f: f, shot: si, pair: k, mm: +(Math.min(-lo, hi) * 1000).toFixed(1)});
      if (inRange) { const d = Math.min(Math.abs(lo), Math.abs(hi)) - HB, q = out.near[k]; if (lo * hi > 0 && (!q || d < q[0])) out.near[k] = [d, f]; } }); });
}
const groups = [];
out.hits.forEach(h => { let g = groups.find(x => x.pair === h.pair && h.f - x.f1 <= 12); if (!g) groups.push(g = {pair: h.pair, shot: h.shot + 1, f0: h.f, f1: h.f, n: 0, max: 0}); g.f1 = h.f; g.n++; if (h.mm > g.max) g.max = h.mm; });
const nearest = Object.keys(out.near).map(k => ({pair: k, smallest_distance_mm: +(out.near[k][0] * 1000).toFixed(1), frame: out.near[k][1]})).sort((a, b) => a.smallest_distance_mm - b.smallest_distance_mm).slice(0, 12);
return JSON.stringify({scene: window.__store.scene, every_nth_frame: EVERY, frames_checked_near_the_roll_cage: out.frames, roll_cage_m: {x: [cb.min.x, cb.max.x], y: [cb.min.y, cb.max.y], walls_z: [Z0, Z1], open: 'front'}, frames_with_contact: new Set(out.hits.map(h => h.f)).size,
  groups: groups.map(g => ({pair: g.pair, shot: g.shot, first_frame: g.f0, last_frame: g.f1, samples: g.n, deepest_mm: g.max})), nearest: nearest,
  shelf_uprights: {shelf: bp.name.replace(/ back panel$/, ''), frames_checked_at_the_shelf: up.frames, front_face_of_the_uprights_x_m: +up.x.toFixed(3), deepest_arm_vertex_x_m: +up.deepest.toFixed(3), frame: up.f, clear_mm: +((up.x - up.deepest) * 1000).toFixed(1)}}, null, 1);
