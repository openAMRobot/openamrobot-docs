// Do the drawn meshes of the fingers and of the last two arm links cut through a wall of a tote? Page side, run with
// intersect_run.js:  node intersect_run.js "grocery=A" totewall.js
// The totes (380 x 228 x 200 mm, 4 mm walls) are the stock tote item of scene A and the totes that stand on the robot.
// An edge of a mesh triangle that crosses the mid-plane of a wall inside the wall rectangle counts as a cut; the depth is
// how far below the rim the edge crosses (above 2 mm). A tote that an arm holds is left out (the rim hook of scene A).
// The intersection measure (intersect.js) leaves totes out, because a hand inside a tote is not a contact.
const K = window.__groceryKit, T = K.T, robot = K.robot, FPS = 24, EVERY = window.__xEvery || 1;
const V = (x, y, z) => new T.Vector3(x, y, z);
const L = .38, W = .228, H = .2, A = .004;
const WALLS = [['+y', 1, W / 2 - A / 2, L / 2], ['-y', 1, -(W / 2 - A / 2), L / 2], ['+x', 0, L / 2 - A / 2, W / 2], ['-x', 0, -(L / 2 - A / 2), W / 2]];  // name, axis, plane, half length
const ARM = {};
['left', 'right'].forEach(s => {
  const Ar = robot.arm[s], map = new Map();
  Ar.gLinks.forEach((g, i) => g.traverse(o => { if (o.isMesh) map.set(o, 'link ' + (i + 1)); }));
  Ar.fingers.forEach((f, i) => f.g.traverse(o => { if (o.isMesh) map.set(o, 'finger ' + (i + 1)); }));
  ARM[s] = [...map].filter(([me, part]) => /finger|link [67]/.test(part)).map(([me, part]) => {
    const g = me.geometry, pos = g.attributes.position, idx = g.index, pts = [], tri = [];
    for (let i = 0; i < pos.count; i++) pts.push(V().fromBufferAttribute(pos, i));
    const n = idx ? idx.count : pos.count;
    for (let i = 0; i < n; i += 3) tri.push(idx ? [idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)] : [i, i + 1, i + 2]);
    return {me: me, part: part, pts: pts, tri: tri};
  });
});
function stateOf(it, t) { const s = it.st; let i = s.length - 1; while (i > 0 && s[i].t > t) i--; return s[i]; }
const hits = []; let frames = 0;
const n = Math.round(K.duration * FPS), shots = K.shots, inv = new T.Matrix4(), mm = new T.Matrix4();
const totes = K.items.filter(it => it.meta.kind === 'tote');
const fixed = robot.g.children.filter(c => Math.abs(c.position.x - .19) < 2e-3 && Math.abs(Math.abs(c.position.y) - .172) < 2e-3 && Math.abs(c.position.z - .416) < 3e-3).map((c, i) => ({obj: c, fixed: true, meta: {name: 'on the robot, ' + (c.position.y > 0 ? 'left' : 'right') + ' ' + i}}));
for (let f = 0; f < n; f += EVERY) {
  const tv = f / FPS; let si = shots.length - 1; while (si > 0 && shots[si].v0 > tv) si--;
  const sh = shots[si]; if (sh.card) continue;
  const t = sh.t0 + (tv - sh.v0) * sh.speed; K.applyState(t); robot.g.updateMatrixWorld(true); frames++;
  totes.concat(fixed).forEach(it => {
    if (it.obj.visible === false) return;
    if (!it.fixed) { const p = stateOf(it, t).parent; if (p === 'L' || p === 'R') return; }  // a tote held by an arm (the rim hook of scene A)
    it.obj.updateMatrixWorld(true); inv.copy(it.obj.matrixWorld).invert();
    ['left', 'right'].forEach(s => ARM[s].forEach(a => {
      mm.multiplyMatrices(inv, a.me.matrixWorld);
      const lp = a.pts.map(q => q.clone().applyMatrix4(mm));
      let any = false; for (const q of lp) if (Math.abs(q.x) < L / 2 + .02 && Math.abs(q.y) < W / 2 + .02 && q.z < H && q.z > -.01) { any = true; break; }
      if (!any) return;
      WALLS.forEach(w => {
        let deep = 0;
        const c = q => w[1] ? q.y : q.x, al = q => w[1] ? q.x : q.y;
        a.tri.forEach(tr => { for (let e = 0; e < 3; e++) { const p0 = lp[tr[e]], p1 = lp[tr[(e + 1) % 3]], d0 = c(p0) - w[2], d1 = c(p1) - w[2]; if (d0 * d1 >= 0) continue;
          const u = d0 / (d0 - d1), z = p0.z + (p1.z - p0.z) * u, x = al(p0) + (al(p1) - al(p0)) * u; if (z < H && z > 0 && Math.abs(x) < w[3] && H - z > deep) deep = H - z; } });
        if (deep > .002) hits.push({f: f, shot: si, k: s + ' ' + a.part + ' / tote ' + (it.meta.name || '') + ' wall ' + w[0], mm: +(deep * 1000).toFixed(1)});
      });
    }));
  });
}
const groups = [];
hits.forEach(h => { let g = groups.find(x => x.k === h.k && h.f - x.f1 <= 12); if (!g) groups.push(g = {k: h.k, shot: h.shot, f0: h.f, f1: h.f, n: 0, max: 0}); g.f1 = h.f; g.n++; if (h.mm > g.max) g.max = h.mm; });
return JSON.stringify({scene: window.__store.scene, frames_checked: frames, totes: totes.concat(fixed).map(t => t.meta.name), frames_with_cut: new Set(hits.map(h => h.f)).size, groups: groups.map(g => ({pair: g.k, shot: g.shot, first_frame: g.f0, last_frame: g.f1, samples: g.n, deepest_below_rim_mm: g.max}))});
