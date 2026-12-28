const c = window.__ctx, T = c.T, sim = c.sim, robot = c.robot;
const floor = new T.Mesh(new T.PlaneGeometry(30, 30), new T.MeshStandardMaterial({color: 0xb9bdc2, roughness: .9}));
floor.receiveShadow = true; c.scene.add(floor);
robot.setPose(0, 0, 0); robot.setLift(.99); c.setStepLift();
const hang = [0, 0, 0, 0, 0, 0, 0];
robot.applyArm('left', hang); robot.applyArm('right', hang);
robot.totes.left.visible = robot.totes.right.visible = false;
c.scene.updateMatrixWorld(true);
const out = [];
const box = new T.Box3().setFromObject(c.step.root);
out.push({bbox: [box.min.toArray(), box.max.toArray()], tris: sim.renderer.info.render.triangles});
const views = {front_right: [1.75, -1.55, 1.15, 0, 0, .58], rear_left: [-1.75, 1.55, 1.15, 0, 0, .58], front: [2.4, 0, .9, 0, 0, .6], top: [0.01, 0, 3.2, 0, 0, .3], side: [0, -2.6, .7, 0, 0, .6], close: [.9, -.5, 1.25, .2, 0, 1.05]};
for (const k in views) {
  const v = views[k];
  sim.camera.fov = 30; sim.camera.updateProjectionMatrix();
  sim.closeUp(v[0], v[1], v[2], v[3], v[4], v[5]);
  sim.render();
  out.push({name: 'model_' + k + '.png', url: sim.renderer.domElement.toDataURL('image/png')});
}
out.push({tris: sim.renderer.info.render.triangles});
robot.setLift(1.34); c.setStepLift(); c.scene.updateMatrixWorld(true);
sim.closeUp(-1.75, 1.55, 1.3, 0, 0, .7); sim.render();
out.push({name: 'model_rear_left_up.png', url: sim.renderer.domElement.toDataURL('image/png')});
return out;
