// Scene B, shot "7 Verify": how much of the case that was placed is hidden by the robot in the main picture
// (page side; run with intersect_run.js). It reads the scene and changes nothing.
// For every frame of the shot: the camera of the shot, 35 points on the top face of the case (its open top, 7 x 5) and
// 20 points on its front face (the end towards the aisle, 5 x 4). A point is hidden if the line from the camera to it
// meets a mesh of the robot (or of an object on the robot) first. Other cases and the shelf are not tested: they stand
// beside and behind the case, the camera looks down on it from the aisle. Also given: the place of the case in the
// picture (pixels of 1920 x 1080).
const K = window.__groceryKit, T = K.T, robot = K.robot, FPS = 24;
const sh = K.shots.find(s => s.name && s.name.indexOf('7 Verify') === 0), it = K.items.find(i => i.meta && (i.meta.label === 'case, oats' || i.meta.name === 'case, oats') && !i.meta.damaged);
const f0 = Math.round(sh.v0 * FPS), f1 = Math.round((sh.v0 + sh.dur) * FPS) - 1, rc = new T.Raycaster(), rows = [];
const [L, W, H] = it.size;
for (let f = f0; f <= f1; f++) {
  const tau = f / FPS - sh.v0, u = tau / sh.dur, t = sh.t0 + tau * sh.speed, b = K.applyState(t), c = sh.cam(u, t, tau);
  robot.g.updateMatrixWorld(true); it.obj.updateWorldMatrix(true, false);
  const cam = new T.PerspectiveCamera(c[6], 16 / 9, .05, 100); cam.up.set(0, 0, 1); cam.position.set(c[0], c[1], c[2]); cam.lookAt(c[3], c[4], c[5]); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
  const m = it.obj.matrixWorld, ctr = new T.Vector3(0, 0, 0).applyMatrix4(m), e0 = new T.Vector3(-L / 2, 0, 0).applyMatrix4(m), sx = Math.hypot(e0.x - b.x, e0.y - b.y) < Math.hypot(ctr.x - b.x, ctr.y - b.y) ? -1 : 1;  // sx: the end of the case that is nearer to the robot
  const pts = [];
  for (let i = 0; i < 7; i++) for (let j = 0; j < 5; j++) pts.push(['top', new T.Vector3((-.5 + .07 + .86 * i / 6) * L, (-.5 + .1 + .8 * j / 4) * W, H).applyMatrix4(m)]);
  for (let j = 0; j < 5; j++) for (let k = 0; k < 4; k++) pts.push(['front', new T.Vector3(sx * (L / 2 + .002), (-.5 + .1 + .8 * j / 4) * W, (.14 + .72 * k / 3) * H).applyMatrix4(m)]);
  const hid = {top: 0, front: 0}; let bb = [1e9, 1e9, -1e9, -1e9];
  pts.forEach(p => { const d = p[1].clone().sub(cam.position), len = d.length(); d.normalize(); rc.set(cam.position, d); rc.near = .05; rc.far = len - .01; if (rc.intersectObject(robot.g, true).length) hid[p[0]]++;
    const v = p[1].clone().project(cam), X = (v.x + 1) * 960, Y = (1 - v.y) * 540; bb = [Math.min(bb[0], X), Math.min(bb[1], Y), Math.max(bb[2], X), Math.max(bb[3], Y)]; });
  rows.push({f: f, top: hid.top, front: hid.front, bb: bb.map(Math.round)});
}
const free = rows.filter(r => r.top <= 3), firstFree = rows.find((r, i) => rows.slice(i).every(q => q.top <= 3));
return JSON.stringify({scene: window.__store.scene, shot: sh.name, first_frame: f0, last_frame: f1, frames: rows.length, points: {top_face: 35, front_face: 20},
  case_in_the_picture_px: {first_frame: rows[0].bb, last_frame: rows[rows.length - 1].bb, order: 'left, top, right, bottom of 1920 x 1080'},
  frames_with_at_most_3_of_35_top_points_hidden: free.length, from_frame_on_at_most_3_of_35_top_points_hidden: firstFree ? firstFree.f : null,
  most_top_points_hidden: Math.max(...rows.map(r => r.top)), most_front_points_hidden: Math.max(...rows.map(r => r.front)),
  front_points_hidden_on_the_last_frame: rows[rows.length - 1].front,
  per_frame: rows.map(r => [r.f, r.top, r.front]), per_frame_columns: 'frame, top points hidden of 35, front points hidden of 20'}, null, 1);
