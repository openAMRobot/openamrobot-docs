const K = window.__groceryKit, an = K.an, robot = K.robot, out = [], M = K.M || {};
out.push('DIMS ' + JSON.stringify(K.DIMS || (K.M && K.M.DIMS) || null));
const sb = robot.selfBoxes(.99, robot.bpX); out.push(sb.map(o => o.name + ' ' + ['min', 'max'].map(k => [o.box[k].x, o.box[k].y, o.box[k].z].map(v => v.toFixed(3)).join(',')).join(' .. ')).join('\n'));
const hand = (p, pitch, yaw, s) => { const a = pitch * Math.PI / 180, y = yaw * Math.PI / 180; return {p, a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-s * Math.sin(y), s * Math.cos(y), 0], strict: true}; };
const xs = [.10, .16, .22, .28, .34, .40, .46, .52, .58, .64, .70, .76], ys = [-.06, .02, .10, .18, .26];
const boxes = sb.filter(o => o.name.indexOf('tote') < 0);
for (const roll of [1, -1]) for (const pitch of [60, 75, 90]) for (const z0 of [.37, .41, .45, .50]) {
  let s = 'roll ' + roll + ' pitch ' + pitch + ' z ' + z0 + ' (x .10...76 per row; rows y -.06 .02 .10 .18 .26): ';
  for (const y of ys) { let prev = null;
    for (const x of xs) {
      let r = an.solve('left', hand([x, y, z0], pitch, 0, roll), .99, robot.bpX, prev ? [prev] : undefined), res = '.';
      if (r.ok) { let j = 0; if (prev) for (let m = 0; m < 7; m++) j = Math.max(j, Math.abs(r.q[m] - prev[m])); prev = r.q; const hit = an.collide('left', r.q, .99, robot.bpX, boxes).hits.length > 0; res = hit ? 'c' : (j > .6 ? 'j' : 'O'); } else prev = null;
      s += res; }
    s += ' '; }
  out.push(s); }
return out.join('\n');
