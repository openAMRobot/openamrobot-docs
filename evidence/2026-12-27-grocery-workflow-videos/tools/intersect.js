// Intersection measure with the drawn geometry (page side; run with intersect_run.js). It reads the scene and changes nothing.
// Arms: the vertices of every drawn mesh of the arm links and fingers against the products on the shelves, the other
// objects and the site boxes (shelf boards, back panels, bench, roll cage, container). A held object: its box against the
// products, the other objects and the site boxes. Depth above 4 mm counts.
// Limits: products are boxes (cans and bottles 82 % of their diameter, full height), so a finger beside a bottle neck can
// count as a contact; the object an arm is about to take or has just set down is left out for that arm (1.2 s); a tote
// with its content and the products inside a tote are not checked against each other; the shelf-ready cases that stand
// on the shelves of scene B are not obstacles of this measure.
const K = window.__groceryKit, T = K.T, robot = K.robot, FPS = 24, EVERY = window.__xEvery || 1, TOL = .004;
const V = (x, y, z) => new T.Vector3(x, y, z);
function obb(c, ax, e, name, kind) { return {c: c, ax: ax, e: e, name: name, kind: kind}; }
function obbFromMatrix(m, size, name, kind, shrinkXY) {  // origin bottom centre, size d, w, h
  const ax = [V(), V(), V()]; m.extractBasis(ax[0], ax[1], ax[2]);
  const s = ax.map(a => a.length()); ax.forEach(a => a.normalize());
  const c = V(0, 0, size[2] / 2).applyMatrix4(m), k = shrinkXY || 1;
  return obb(c, ax, [size[0] / 2 * s[0] * k, size[1] / 2 * s[1] * k, size[2] / 2 * s[2]], name, kind);
}
function obbFromBox3(b, name, kind) { const c = V(), h = V(); b.getCenter(c); b.getSize(h).multiplyScalar(.5); return obb(c, [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)], [h.x, h.y, h.z], name, kind); }
function satDepth(a, b) {  // penetration depth of two boxes, 0 if apart
  const d = b.c.clone().sub(a.c), axes = [];
  for (let i = 0; i < 3; i++) { axes.push(a.ax[i]); axes.push(b.ax[i]); }
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const x = V().crossVectors(a.ax[i], b.ax[j]); if (x.lengthSq() > 1e-8) axes.push(x.normalize()); }
  let min = 1e9;
  for (const L of axes) {
    let ra = 0, rb = 0;
    for (let i = 0; i < 3; i++) { ra += a.e[i] * Math.abs(a.ax[i].dot(L)); rb += b.e[i] * Math.abs(b.ax[i].dot(L)); }
    const o = ra + rb - Math.abs(d.dot(L));
    if (o <= 0) return 0;
    if (o < min) min = o;
  }
  return min;
}
function pointDepth(p, b) {  // how deep a point is inside a box (0 if outside)
  let min = 1e9;
  for (let i = 0; i < 3; i++) { const o = b.e[i] - Math.abs((p.x - b.c.x) * b.ax[i].x + (p.y - b.c.y) * b.ax[i].y + (p.z - b.c.z) * b.ax[i].z); if (o <= 0) return 0; if (o < min) min = o; }
  return min;
}
// arm meshes with a part name
const ARM = {};
['left', 'right'].forEach(s => {
  const A = robot.arm[s], map = new Map();
  A.gLinks.forEach((g, i) => g.traverse(o => { if (o.isMesh) map.set(o, 'link ' + (i + 1)); }));
  A.fingers.forEach((f, i) => f.g.traverse(o => { if (o.isMesh) map.set(o, 'finger ' + (i + 1)); }));
  ARM[s] = [...map].map(([me, part]) => {
    const g = me.geometry; if (!g.boundingBox) g.computeBoundingBox();
    const pos = g.attributes.position, n = pos.count, step = Math.max(1, Math.floor(n / 1200)), pts = [];
    for (let i = 0; i < n; i += step) pts.push(V().fromBufferAttribute(pos, i));
    const c = V(), h = V(); g.boundingBox.getCenter(c); g.boundingBox.getSize(h);
    return {me: me, part: part, pts: pts, c: c, h: [h.x / 2, h.y / 2, h.z / 2]};
  });
});
function meshObb(a) {
  const m = a.me.matrixWorld, ax = [V(), V(), V()]; m.extractBasis(ax[0], ax[1], ax[2]);
  const s = ax.map(x => x.length()); ax.forEach(x => x.normalize());
  return obb(a.c.clone().applyMatrix4(m), ax, [a.h[0] * s[0], a.h[1] * s[1], a.h[2] * s[2]], a.part, 'arm');
}
const stock = (K._stock || []).map(s => { const p = K.PT[K.VAR[s.name].type], cyl = K.VAR[s.name].type !== 'carton';
  return obbFromMatrix(new T.Matrix4().makeRotationZ(s.yaw).setPosition(s.x, s.y, s.z), [p.d, p.w, p.h], 'shelf product ' + K.VAR[s.name].type, 'stock', cyl ? .82 : 1); });
const site = K.colliders.filter(c => c.arm !== false).map(c => Object.assign(obbFromBox3(c.box, c.name, 'site'), {src: c}));
const SKIPK = {slot: 1, trolley: 1, bag: 1};
function stateOf(it, t) { const s = it.st; let i = s.length - 1; while (i > 0 && s[i].t > t) i--; return s[i]; }
function heldBy(it, t) { const p = stateOf(it, t).parent; return p === 'L' ? 'left' : p === 'R' ? 'right' : null; }
function nearGrasp(it, side, t) { const k = side === 'left' ? 'L' : 'R'; return it.st.some(s => s.parent === k && Math.abs(s.t - t) < 1.2) || [-1.2, -.6, 0, .6, 1.2].some(d => heldBy(it, t + d) === side); }
const out = {scene: window.__store.scene, every: EVERY, frames: 0, stock: stock.length, hits: []};
const n = Math.round(K.duration * FPS), shots = K.shots;
for (let f = 0; f < n; f += EVERY) {
  const tv = f / FPS; let si = shots.length - 1; while (si > 0 && shots[si].v0 > tv) si--;
  const sh = shots[si]; if (sh.card) continue;
  const t = sh.t0 + (tv - sh.v0) * sh.speed, b = K.applyState(t);
  robot.g.updateMatrixWorld(true);
  out.frames++;
  const near = o => Math.abs(o.c.x - b.x) < 1.25 && Math.abs(o.c.y - b.y) < 1.25 || (o.kind === 'site' && !(o.src.box.max.x < b.x - 1.3 || o.src.box.min.x > b.x + 1.3 || o.src.box.max.y < b.y - 1.3 || o.src.box.min.y > b.y + 1.3));
  const st = stock.filter(near), sb = site.filter(o => near(o) && !(o.src.until !== undefined && t > o.src.until) && !(o.src.from !== undefined && t < o.src.from));
  const its = K.items.filter(it => it.size && it.obj.visible !== false && !SKIPK[it.meta.kind]).map(it => Object.assign(obbFromMatrix(it.obj.matrixWorld, it.size, (it.meta.kind || 'item') + ' ' + (it.meta.name || ''), 'item', it.meta.type && it.meta.type !== 'carton' ? .82 : 1), {it: it, held: heldBy(it, t)}));
  const push = (a, o, d, extra) => out.hits.push(Object.assign({f: f, t: +t.toFixed(2), shot: si, a: a, o: o.name, ok: o.kind, mm: +(d * 1000).toFixed(1)}, extra || {}));
  // 1. arms
  ['left', 'right'].forEach(s => {
    ARM[s].forEach(a => {
      const A = meshObb(a); let wp = null;
      const test = (o) => {
        if (!satDepth(A, o)) return;
        if (!wp) wp = a.pts.map(p => p.clone().applyMatrix4(a.me.matrixWorld));
        let d = 0; for (const p of wp) { const x = pointDepth(p, o); if (x > d) d = x; }
        if (d > TOL) push(s + ' ' + a.part, o, d);
      };
      st.forEach(test); sb.forEach(test);
      its.forEach(o => { if (o.held || o.it.meta.kind === 'tote') return; if (nearGrasp(o.it, s, t)) return; if (near(o)) test(o); });
    });
  });
  // 2. held objects
  its.filter(o => o.held).forEach(h => {
    const tag = 'held ' + h.name, isTote = h.it.meta.kind === 'tote';
    st.forEach(o => { const d = satDepth(h, o); if (d > TOL) push(tag, o, d); });
    sb.forEach(o => { const d = satDepth(h, o); if (d > TOL) push(tag, o, d); });
    its.forEach(o => { if (isTote || o === h || o.held || o.it.meta.kind === 'tote' || !near(o)) return; const d = satDepth(h, o); if (d > TOL) push(tag, o, d); });
  });
}
// groups: same pair, frames joined when not more than 12 frames apart
const groups = [];
out.hits.forEach(h => { const k = h.a + ' / ' + h.o; let g = groups.find(x => x.k === k && h.f - x.f1 <= 12); if (!g) groups.push(g = {k: k, shot: h.shot, f0: h.f, f1: h.f, n: 0, max: 0}); g.f1 = h.f; g.n++; if (h.mm > g.max) g.max = h.mm; });
const fr = new Set(out.hits.map(h => h.f));
return JSON.stringify({scene: out.scene, every_nth_frame: EVERY, frames_checked: out.frames, shelf_products: out.stock, frames_with_contact: fr.size, deepest_mm: groups.reduce((m, g) => Math.max(m, g.max), 0), groups: groups.map(g => ({pair: g.k, shot: g.shot, first_frame: g.f0, last_frame: g.f1, samples: g.n, deepest_mm: g.max})), shots: shots.map((s, i) => ({i: i, name: (s.name || '').slice(0, 60), f0: Math.round(s.v0 * FPS), f1: Math.round((s.v0 + s.dur) * FPS), card: !!s.card}))});
