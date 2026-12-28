// Base clearance: the outline of the base (853 x 582 mm, centred on the robot origin) against every obstacle box that
// reaches below 0.32 m, sampled every 0.1 s of simulation time over all shots. Distances in the floor plane.
var K = window.__groceryKit, L = .4267, W = .2912, pts = [], i, out = {scene: (new URLSearchParams(location.search)).get('grocery'), sample_s: .1, min_m: {}, contacts: 0};
for (i = -L; i <= L + 1e-6; i += .02) pts.push([i, W], [i, -W]);
for (i = -W; i <= W + 1e-6; i += .02) pts.push([L, i], [-L, i]);
var cols = K.colliders.filter(function (c) { return c.box.min.z < .32 && !/tote|riser|carrier|case|tray|product/i.test(c.name); });
var tmax = 0; (K.shots || []).forEach(function (s) { if (s.t0 !== undefined && s.speed) tmax = Math.max(tmax, s.t0 + s.dur * s.speed); });
for (var t = 0; t <= tmax; t += .1) {
  var p = K.baseAt(t), c = Math.cos(p.yaw), s = Math.sin(p.yaw);
  cols.forEach(function (col) {
    var b = col.box, d = 1e9;
    pts.forEach(function (q) { var x = p.x + c * q[0] - s * q[1], y = p.y + s * q[0] + c * q[1], dx = Math.max(b.min.x - x, 0, x - b.max.x), dy = Math.max(b.min.y - y, 0, y - b.max.y); d = Math.min(d, Math.hypot(dx, dy)); });
    var m = out.min_m[col.name]; if (!m || d < m[0]) out.min_m[col.name] = [+d.toFixed(3), +t.toFixed(1), +p.x.toFixed(2), +p.y.toFixed(2), Math.round(p.yaw * 180 / Math.PI)];
  });
}
Object.keys(out.min_m).forEach(function (k) { if (out.min_m[k][0] > .6) delete out.min_m[k]; else if (out.min_m[k][0] <= 0) out.contacts++; });
out.t_max = +tmax.toFixed(1); out.obstacles = cols.length;
return out;
