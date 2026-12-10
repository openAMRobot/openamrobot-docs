#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Short MuJoCo clips of the OpenAMRobot 2.0 twin for the rc.2 docs (Anand's request, 8 Dec 2026).

  MUJOCO_GL=egl python render_clips.py --mjcf <build>/bp000/openamrobot_bp000.xml --out <dir>

The model is the one simulation/tools/generate.py writes; this script only adds a sky gradient for the background and a camera
path. Motion is real simulation at the model's own step (1/1500 s): the model's position actuators are driven from its keyframes
(lift stops L1000 / L1175 / L1350, arm poses home / hands_up), the base stands on the floor. Frames at 30 per second.
"""
import argparse
import pathlib

import imageio.v2 as imageio
import mujoco
import numpy as np

W, H, FPS = 1280, 720, 30


def load(path):
    spec = mujoco.MjSpec.from_file(str(path))
    sky = spec.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
                           rgb1=[0.75, 0.82, 0.90], rgb2=[0.25, 0.30, 0.38], width=512, height=3072)
    del sky
    m = spec.compile()
    m.vis.global_.offwidth, m.vis.global_.offheight = max(W, 1600), max(H, 1200)
    return m


def cam(lookat, distance, azimuth, elevation):
    c = mujoco.MjvCamera()
    c.lookat[:] = lookat
    c.distance, c.azimuth, c.elevation = distance, azimuth, elevation
    return c


def segment(m, d, renderer, writer, ctrl_from, ctrl_to, seconds, camera_at):
    """Drive ctrl linearly from ctrl_from to ctrl_to over `seconds` (smoothstep), writing frames; camera_at(t_global) -> camera."""
    steps = int(round(seconds / m.opt.timestep))
    per_frame = int(round(1.0 / (FPS * m.opt.timestep)))
    for k in range(steps):
        a = k / max(steps - 1, 1)
        a = a * a * (3 - 2 * a)
        d.ctrl[:] = (1 - a) * ctrl_from + a * ctrl_to
        mujoco.mj_step(m, d)
        if k % per_frame == 0:
            renderer.update_scene(d, camera=camera_at(d.time))
            writer.append_data(renderer.render())


def clip(m, out, plan, camera_at, start_key):
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, m.key(start_key).id)
    renderer = mujoco.Renderer(m, H, W)
    with imageio.get_writer(out, fps=FPS, codec="libx264", quality=8, macro_block_size=8) as writer:
        for frm, to, seconds in plan:
            segment(m, d, renderer, writer, m.key(frm).ctrl.copy(), m.key(to).ctrl.copy(), seconds, camera_at)
    renderer.close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mjcf", required=True)
    p.add_argument("--out", required=True)
    o = p.parse_args()
    out = pathlib.Path(o.out)
    out.mkdir(parents=True, exist_ok=True)
    m = load(o.mjcf)
    # 1. Orbit: the robot holding L1175_home while the camera goes once around it.
    clip(m, out / "01_twin_orbit_L1175_home.mp4", [("L1175_home", "L1175_home", 12.0)],
         lambda t: cam([0.05, 0.0, 0.80], 1.85, 135 + 30 * t, -12), "L1175_home")
    # 2. Lift: L1000 -> L1350 -> L1000 with the arms at home.
    clip(m, out / "02_lift_L1000_L1350.mp4",
         [("L1000_home", "L1000_home", 1.5), ("L1000_home", "L1350_home", 6.0), ("L1350_home", "L1350_home", 2.0),
          ("L1350_home", "L1000_home", 6.0), ("L1000_home", "L1000_home", 1.5)],
         lambda t: cam([0.05, 0.0, 0.90], 2.05, 120, -8), "L1000_home")
    # 3. Arms: home -> hands_up -> home at L1175.
    clip(m, out / "03_arms_home_hands_up.mp4",
         [("L1175_home", "L1175_home", 1.0), ("L1175_home", "L1175_hands_up", 5.0), ("L1175_hands_up", "L1175_hands_up", 2.0),
          ("L1175_hands_up", "L1175_home", 5.0), ("L1175_home", "L1175_home", 1.0)],
         lambda t: cam([0.12, 0.0, 1.0], 1.75, 155, -10), "L1175_home")
    # 4. Still: L1175_hands_up after the arms settle.
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, m.key("L1175_hands_up").id)
    d.ctrl[:] = m.key("L1175_hands_up").ctrl
    for _ in range(int(2.0 / m.opt.timestep)):
        mujoco.mj_step(m, d)
    r = mujoco.Renderer(m, 1200, 1600)
    r.update_scene(d, camera=cam([0.12, 0.0, 0.95], 1.8, 145, -12))
    imageio.imwrite(out / "04_still_L1175_hands_up.png", r.render())
    r.close()
    print("written:", sorted(x.name for x in out.iterdir()))


if __name__ == "__main__":
    main()
