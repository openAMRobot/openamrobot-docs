// staff figure against the robot outline and the floor obstacles, every 0.1 s of simulation time
var K = window.__groceryKit, st = window.__store, acts = K.dyn.children.filter(function (g) { return g.children.some(function (c) { return c.geometry && c.geometry.type === 'SphereGeometry' && Math.abs(c.position.z - 1.63) < 1e-6; }); }), L = .4267, W = .2912, pts = [], i, out = {figures: acts.length, rows: []};
for (i = -L; i <= L + 1e-6; i += .02) pts.push([i, W], [i, -W]);
for (i = -W; i <= W + 1e-6; i += .02) pts.push([L, i], [-L, i]);
var cols = K.colliders.filter(function (c) { return /pallet|roll cage|container|shelf row \d (plinth|back)|rack|bench|dock|trolley/i.test(c.name); });
var tmax = 0; (K.shots || []).forEach(function (s) { if (s.t0 !== undefined && s.speed) tmax = Math.max(tmax, s.t0 + s.dur * s.speed); });
acts.forEach(function (a, ai) {
  var minR = [9], minO = {};
  for (var t = 0; t <= tmax; t += .1) {
    K.applyState(t); var p = [a.position.x, a.position.y], b = K.baseAt(t), c = Math.cos(b.yaw), s = Math.sin(b.yaw), d = 9;
    pts.forEach(function (q) { d = Math.min(d, Math.hypot(b.x + c * q[0] - s * q[1] - p[0], b.y + s * q[0] + c * q[1] - p[1])); });
    if (d < minR[0]) minR = [+d.toFixed(2), +t.toFixed(1), +p[0].toFixed(2), +p[1].toFixed(2), +b.x.toFixed(2), +b.y.toFixed(2)];
    cols.forEach(function (col) { var bx = col.box, dx = Math.max(bx.min.x - p[0], 0, p[0] - bx.max.x), dy = Math.max(bx.min.y - p[1], 0, p[1] - bx.max.y), dd = Math.hypot(dx, dy); if (!minO[col.name] || dd < minO[col.name][0]) minO[col.name] = [+dd.toFixed(2), +t.toFixed(1), +p[0].toFixed(2), +p[1].toFixed(2)]; });
  }
  Object.keys(minO).forEach(function (k) { if (minO[k][0] > .45) delete minO[k]; });
  out.rows.push({figure: ai, min_to_robot_outline_m: minR, min_to_obstacles_m: minO});
});
out.t_max = +tmax.toFixed(1);
return out;
