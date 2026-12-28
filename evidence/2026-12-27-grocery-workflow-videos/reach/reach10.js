const K = window.__groceryKit, an = K.an, robot = K.robot, out = [];
const hand = (p, pitch, yaw, s) => { const a = pitch * Math.PI / 180, y = yaw * Math.PI / 180; return {p, a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-s * Math.sin(y), s * Math.cos(y), 0], strict: true}; };
const boxes = robot.selfBoxes(.99, robot.bpX).filter(o => o.name.indexOf('tote') < 0);
// way points of the left hand: carrier left (A), shift lane, centre front, shift to the right position (B)
const route = (xc, xs, xf) => [[xc, .26], [xs, .26], [xs, .10], [xf, .10], [xs, .10], [xs, -.06], [xc, -.06]];
for (const pitch of [60, 67, 75]) for (const z of [.50, .53, .56, .59, .62]) for (const roll of [1, -1]) for (const [xc, xs, xf] of [[.34, .42, .64], [.34, .40, .60], [.30, .40, .64]]) {
  const wp = route(xc, xs, xf); let q = null, s = '', worst = 0, okAll = true;
  // start solution
  let r = an.solve('left', hand([wp[0][0], wp[0][1], z], pitch, 0, roll), .99, robot.bpX);
  if (!r.ok) { out.push(`pitch ${pitch} z ${z} roll ${roll} xc ${xc} xs ${xs} xf ${xf}: start fails`); continue; }
  q = r.q;
  for (let i = 1; i < wp.length && okAll; i++) { const a = wp[i - 1], b = wp[i], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .02); let seg = 'O';
    for (let k = 1; k <= n; k++) { const u = k / n, p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z]; const r2 = an.solve('left', hand(p, pitch, 0, roll), .99, robot.bpX, [q]);
      if (!r2.ok) { seg = 'F@' + p.map(v => v.toFixed(2)).slice(0, 2); okAll = false; break; }
      let j = 0; for (let m = 0; m < 7; m++) j = Math.max(j, Math.abs(r2.q[m] - q[m])); worst = Math.max(worst, j); if (j > .5) { seg = 'J@' + p.map(v => v.toFixed(2)).slice(0, 2); okAll = false; break; }
      q = r2.q; if (an.collide('left', q, .99, robot.bpX, boxes).hits.length) seg = 'c'; }
    s += seg + ' '; }
  out.push(`pitch ${pitch} z ${z} roll ${roll} xc ${xc} xs ${xs} xf ${xf}: ${s} maxstep ${worst.toFixed(2)}`); }
return out.join('\n');
