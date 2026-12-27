const K = window.__groceryKit, an = K.an, robot = K.robot, out = [];
const hand = (p, pitch, yaw, s) => { const a = pitch * Math.PI / 180, y = yaw * Math.PI / 180; return {p, a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-s * Math.sin(y), s * Math.cos(y), 0], strict: true}; };
const xs = [.07, .11, .15, .19, .23, .27, .31], ys = [.10, .127, .15, .172, .20, .23];
for (const sh of [.99, 1.04]) { const boxes = robot.selfBoxes(sh, robot.bpX);
  for (const pitch of [45, 60]) for (const yaw of [0, -90, -135]) for (const z0 of [.495, .55, .615]) {
    let s = 'sh ' + sh + ' pitch ' + pitch + ' yaw ' + yaw + ' z0 ' + z0 + ' (rows x .07..31, cols y .10 .127 .15 .172 .20 .23): ';
    let prev = null;
    for (const x of xs) { for (const y of ys) {
      let r = an.solve('left', hand([x, y, z0], pitch, yaw, 1), sh, robot.bpX, prev ? [prev] : undefined), res = '.';
      if (r.ok) { prev = r.q; let q = r.q, ok = true, hit = an.collide('left', q, sh, robot.bpX, boxes).hits.length > 0;
        for (let i = 1; i <= 10 && ok; i++) { const k = an.solve('left', hand([x, y, z0 + .021 * i], pitch, yaw, 1), sh, robot.bpX, [q]); let j = 0; if (k.ok) for (let m = 0; m < 7; m++) j = Math.max(j, Math.abs(k.q[m] - q[m])); if (!k.ok || j > .5) ok = false; else { q = k.q; if (an.collide('left', q, sh, robot.bpX, boxes).hits.length) hit = true; } }
        res = ok ? (hit ? 'c' : 'O') : (hit ? 'x' : 'g'); }
      s += res; } s += ' '; }
    out.push(s); }
}
return out.join('\n');
