// Scene B: width of the gripper and wrist on the arm model, and the clearance of the arm in the centre channel of the carrier.
// 1) profile: extent of the mesh vertices of the right gripper and wrist (fingers and the last two arm links) across the tool axis,
//    in the end-effector frame, in 20 mm slices, at the grasp of the new case. Until review pass 9 all vertices of the arm were taken,
//    so that with a folded arm the elbow fell into the slices; the grasp pose of pass 9 showed that;
// 2) clearance: while the right gripper is between the two case positions (step 6), the smallest distance in y between any
//    right-arm vertex inside the carrier volume and the wall of the empty tray on the right position (y = -channel / 2),
//    from 1 s before the grasp of the new case (the gripper is down in the channel) until the case is lifted.
const K = window.__groceryKit, T = K.T, robot = K.robot, m = window.__store.marks, d = K.B.dims;
const v = new T.Vector3(), inv = new T.Matrix4(), ee = new T.Matrix4();
function verts(side, fn) {
  let root = null; robot.g.traverse(o => { if (o.name === 'openarm_' + side) root = o; });
  root.traverse(o => {
    if (!o.isMesh || !o.visible) return;
    const p = o.geometry.attributes.position;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); fn(v); }
  });
}
K.applyState(m.caseGrip2);
ee.copy(robot.g.matrixWorld).multiply(robot.arm.right.ee); inv.copy(ee).invert();
const slices = {};
const hand = new Set(); robot.arm.right.gLinks.forEach((g, i) => g.traverse(o => { if (o.isMesh) { if (i >= 5) hand.add(o); else hand.delete(o); } })); robot.arm.right.fingers.forEach(f => f.g.traverse(o => { if (o.isMesh) hand.add(o); }));
const hv = fn => hand.forEach(o => { if (!o.visible) return; const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); fn(v); } });
hv(p => { const q = p.clone().applyMatrix4(inv), k = Math.floor(-q.z / .02); if (k < -4 || k > 14) return; const s = slices[k] || (slices[k] = {x0: 9, x1: -9, y0: 9, y1: -9}); s.x0 = Math.min(s.x0, q.x); s.x1 = Math.max(s.x1, q.x); s.y0 = Math.min(s.y0, q.y); s.y1 = Math.max(s.y1, q.y); });
const profile = Object.keys(slices).map(Number).sort((a, b) => a - b).map(k => ({along_tool_axis_mm: [k * 20, k * 20 + 20], width_x_mm: Math.round((slices[k].x1 - slices[k].x0) * 1000), width_y_mm: Math.round((slices[k].y1 - slices[k].y0) * 1000)}));
const rinv = new T.Matrix4(); let best = {c: 9, t: 0}, n = 0;
for (let t = m.caseGrip2 - 1; t <= m.caseUp; t += .1) {
  K.applyState(t); rinv.copy(robot.g.matrixWorld).invert();
  let c = 9;
  verts('right', p => { const q = p.clone().applyMatrix4(rinv); if (q.x > d.X0 && q.x < d.X1 && q.z > d.PZ && q.z < d.PZ + d.CH) c = Math.min(c, q.y + d.channel / 2); });
  if (c < 9) { n++; if (c < best.c) best = {c: c, t: +t.toFixed(1)}; }
}
// the same for the left arm while it sets the empty tray on the right position (step 5): distance to the wall of the case on the left position
let bestL = {c: 9, t: 0}, nL = 0;
for (let t = m.trayOn - 6; t <= m.trayOn; t += .1) {
  K.applyState(t); rinv.copy(robot.g.matrixWorld).invert();
  let c = 9;
  verts('left', p => { const q = p.clone().applyMatrix4(rinv); if (q.x > d.X0 && q.x < d.X1 && q.z > d.PZ && q.z < d.PZ + d.CH) c = Math.min(c, d.channel / 2 - q.y); });
  if (c < 9) { nL++; if (c < bestL.c) bestL = {c: c, t: +t.toFixed(1)}; }
}
return JSON.stringify({scene: 'B', step5_left_arm: {samples_in_the_carrier_volume: nL, smallest_clearance_to_the_case_wall_mm: +(bestL.c * 1000).toFixed(1), at_sim_time_s: bestL.t}, carrier: {plate_top_m: d.PZ, case_mm: [d.CL * 1000, d.CW * 1000, d.CH * 1000], channel_mm: Math.round(d.channel * 1000), case_rear_x_m: +d.X0.toFixed(3), case_front_x_m: +d.X1.toFixed(3), width_over_cases_mm: Math.round((d.channel + 2 * d.CW) * 1000)},
  gripper_and_wrist_profile_in_tool_frame: profile, samples_with_the_right_arm_between_the_positions: n, smallest_clearance_to_the_tray_wall_mm: +(best.c * 1000).toFixed(1), at_sim_time_s: best.t}, null, 1);
