const K = window.__groceryKit, an = K.an, robot = K.robot, out = [];
const hand = (p, pitch, yaw, s) => { const a = pitch * Math.PI / 180, y = yaw * Math.PI / 180; return {p, a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-s * Math.sin(y), s * Math.cos(y), 0], strict: true}; };
const xs = [.22, .28, .34, .40, .46, .52, .56, .60, .64, .68, .72, .76], ys = [-.06, .02, .10, .18, .26];
const boxes = robot.selfBoxes(.99, robot.bpX).filter(o => o.name.indexOf('tote') < 0);
for (const roll of [1]) for (const pitch of [90, 75, 60]) for (const z0 of [.50, .56, .62, .68, .74, .80]) {
  let s = 'roll ' + roll + ' pitch ' + pitch + ' z ' + z0 + ' (x .22 .28 .34 .40 .46 .52 .56 .60 .64 .68 .72 .76; rows y -.06 .02 .10 .18 .26): ';
  for (const y of ys) { let prev = null;
    for (const x of xs) {
      let r = an.solve('left', hand([x, y, z0], pitch, 0, roll), .99, robot.bpX, prev ? [prev] : undefined), res = '.';
      if (r.ok) { let j = 0; if (prev) for (let m = 0; m < 7; m++) j = Math.max(j, Math.abs(r.q[m] - prev[m])); prev = r.q; const hit = an.collide('left', r.q, .99, robot.bpX, boxes).hits.length > 0; res = hit ? 'c' : (j > .6 ? 'j' : 'O'); } else prev = null;
      s += res; }
    s += ' '; }
  out.push(s); }
// gripper geometry: bounding box of the left gripper meshes in the hand frame
try { const T = K.T, a = robot.arm.left; const bb = new T.Box3(); const inv = new T.Matrix4(); robot.g.updateMatrixWorld(true); const hand0 = a.gLinks[6]; inv.copy(hand0.matrixWorld).invert(); hand0.traverse(o => { if (o.isMesh) { o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(inv, o.matrixWorld)); bb.union(b); } }); out.push('link7+gripper bbox in link frame: ' + JSON.stringify([bb.min.toArray().map(v => +v.toFixed(3)), bb.max.toArray().map(v => +v.toFixed(3))])); } catch (e) { out.push('bbox err ' + e.message); }
return out.join('\n');
