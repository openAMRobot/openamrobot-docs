const K = window.__groceryKit, an = K.an, out = [];
const hand = (p, pitch, yaw, s) => { const a = pitch * Math.PI / 180, y = yaw * Math.PI / 180; return {p, a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-s * Math.sin(y), s * Math.cos(y), 0], strict: true}; };
function column(side, x, y, z0, z1, pitch, yaw, roll, sh) {
  const s = side === 'L' ? 'left' : 'right';
  let r = K.ik(side, hand([x, y, z0], pitch, yaw, roll), sh, null, '', 'try');
  if (!r.ok) return null;
  let q = r.q, z = z0;
  for (let zz = z0 + .02; zz <= z1 + 1e-6; zz += .02) { const k = an.solve(s, hand([x, y, zz], pitch, yaw, roll), sh, .06, [q]); if (!k.ok) break; let j = 0; for (let i = 0; i < 7; i++) j = Math.max(j, Math.abs(k.q[i] - q[i])); if (j > .5) break; q = k.q; z = zz; }
  return z;
}
for (const [pitch, yaw] of [[45, -90], [45, -45], [45, -135], [60, -90]]) {
  let s = 'L tote, pitch ' + pitch + ' roll + yaw ' + yaw + ': highest z from z0, sh .99; y = .12 .14 .172 .21\n';
  for (const z0 of [.495, .535, .615]) for (const x of [.07, .15, .23, .31]) { s += '  z0 ' + z0 + ' x ' + x + ': '; for (const y of [.12, .14, .172, .21]) { const z = column('L', x, y, z0, .9, pitch, yaw, 1, .99); s += (z === null ? ' --- ' : z.toFixed(2)) + '  '; } s += '\n'; }
  out.push(s);
}
return out.join('\n');
