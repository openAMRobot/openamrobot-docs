const K = window.__groceryKit, an = K.an, out = [];
const hand = (p, pitch, yaw, s) => { const a = pitch * Math.PI / 180, y = yaw * Math.PI / 180; return {p, a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-s * Math.sin(y), s * Math.cos(y), 0], strict: true}; };
// continuation upward from a solved low point: returns the highest z reached continuously
function column(side, x, y, z0, z1, pitch, yaw, roll, sh) {
  const s = side === 'L' ? 'left' : 'right';
  let r = K.ik(side, hand([x, y, z0], pitch, yaw, roll), sh, null, '', 'try');
  if (!r.ok) return null;
  let q = r.q, z = z0;
  for (let zz = z0 + .02; zz <= z1 + 1e-6; zz += .02) { const k = an.solve(s, hand([x, y, zz], pitch, yaw, roll), sh, .06, [q]); if (!k.ok) break; let j = 0; for (let i = 0; i < 7; i++) j = Math.max(j, Math.abs(k.q[i] - q[i])); if (j > .5) break; q = k.q; z = zz; }
  return z;
}
for (const [pitch, roll] of [[45, 1], [60, 1], [60, -1], [45, -1]]) {
  let s = 'L tote, pitch ' + pitch + ' roll ' + roll + ' yaw 0: highest z reached from z0 (z0=.495 can / .535 carton / .615 bottle), sh .99\n';
  for (const z0 of [.495, .535, .615]) for (const x of [.19, .25, .31]) { s += '  z0 ' + z0 + ' x ' + x + ': '; for (const y of [.118, .1335, .172, .2105, .232]) { const z = column('L', x, y, z0, .86, pitch, 0, roll, .99); s += (z === null ? ' --- ' : z.toFixed(2)) + '  '; } s += '\n'; }
  out.push(s);
}
// shelf S1 carton reach in depth (fronting), pitch 45, yaw 0
for (const roll of [1, -1]) { let s = 'L shelf z=.635 (S1 carton) and z=.975 (S2 carton), .60 (S1 can), .94 (S2 can), 1.055 (S2 bottle) pitch 45 yaw 0 roll ' + roll + ': x .62 .66 .70 .74 .78 at y .02 .10 .18 .25\n';
  for (const z of [.60, .635, .94, .975, 1.055]) { s += '  z ' + z + ': '; for (const y of [.02, .10, .18, .25]) { for (const x of [.62, .66, .70, .74, .78]) s += K.ik('L', hand([x, y, z], 45, 0, roll), .99, null, '', 'try').ok ? 'O' : '.'; s += ' '; } s += '\n'; }
  out.push(s); }
{ let s = 'L shelf yaw -45 roll + pitch 45, same grid\n';
  for (const z of [.60, .635, .94, .975, 1.055]) { s += '  z ' + z + ': '; for (const y of [.02, .10, .18, .25]) { for (const x of [.62, .66, .70, .74, .78]) s += K.ik('L', hand([x, y, z], 45, -45, 1), .99, null, '', 'try').ok ? 'O' : '.'; s += ' '; } s += '\n'; }
  out.push(s); }
return out.join('\n');
