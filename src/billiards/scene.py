"""A four-corner table, two balls and a sliding cue."""

from itertools import product
from math import sqrt

import mujoco as mj
import numpy as np

X, Y = 0.60, 0.30  # Half-length and half-width in metres
CUT = 0.085
RADIUS = 0.0286
WHITE = (-0.24, -0.12, RADIUS)
RED = (0.20, 0.10, RADIUS)
GAP = 0.030
TIP = 0.006


def build_scene_spec() -> mj.MjSpec:
    spec = mj.MjSpec()
    spec.option.timestep = .001
    spec.stat.extent = 1.42
    world = spec.worldbody

    # Clip each corner of the bed and stop the rails at the cuts.
    vertices = []
    for i, j, z in product((-1, 1), (-1, 1), (-.04, 0)):
        vertices.extend((i*X, j*(Y-CUT), z, i*(X-CUT), j*Y, z))
    spec.add_mesh(name="bed", uservert=vertices)
    world.add_geom(name="felt", type=mj.mjtGeom.mjGEOM_MESH, meshname="bed",
                   rgba=(.025, .39, .25, 1), condim=6,
                   friction=(.25, .001, .00045), solref=(.004, 1))
    impact = dict(solref=(.004, .22), priority=1)
    rail = dict(type=mj.mjtGeom.mjGEOM_BOX, rgba=(.025, .18, .13, 1), **impact)
    for sign in (-1, 1):
        world.add_geom(pos=(sign*(X+.034), 0, 0), size=(.034, Y-CUT, .04), **rail)
        world.add_geom(pos=(0, sign*(Y+.034), 0), size=(X-CUT, .034, .04), **rail)
    world.add_site(name="target", pos=(X-CUT/2, Y-CUT/2, 0),
                   size=(.007, 0, 0), rgba=(1, .68, .12, 1))

    # Only the white ball accepts the tip's collision bit (2).
    for name, pos, color, mask in (
        ("cue_ball", WHITE, (1, 1, 1, 1), 3),
        ("object_ball", RED, (.87, .025, .035, 1), 1),
    ):
        ball = world.add_body(name=name, pos=pos)
        ball.add_freejoint()
        ball.add_geom(name=name, type=mj.mjtGeom.mjGEOM_SPHERE, size=(RADIUS, 0, 0),
                      mass=.17, rgba=color, conaffinity=mask, solref=(.004, .16))

    # Pivot around the white ball, then slide along the selected direction.
    direction = np.array([2, 1, 0]) / sqrt(5)
    offset = direction * (RADIUS + GAP + TIP)
    cue = world.add_body(name="cue", pos=WHITE - offset)
    cue.add_joint(name="yaw", type=mj.mjtJoint.mjJNT_HINGE, pos=offset, axis=(0, 0, 1))
    cue.add_joint(name="stroke", type=mj.mjtJoint.mjJNT_SLIDE, axis=direction)
    cue.add_geom(name="tip", type=mj.mjtGeom.mjGEOM_SPHERE, size=(TIP, 0, 0),
                 rgba=(.14, .4, .85, 1), contype=2, conaffinity=0, **impact)
    cue.add_geom(name="shaft", type=mj.mjtGeom.mjGEOM_CYLINDER,
                 fromto=(0, 0, 0, *(-.25*direction)), size=(.006, 0, 0),
                 mass=.48, rgba=(.93, .66, .32, 1), contype=0, conaffinity=0)
    return spec


def main():
    from mujoco import viewer

    model = build_scene_spec().compile()
    data = mj.MjData(model)
    mj.mj_forward(model, data)
    viewer.launch(model, data)


if __name__ == "__main__":
    main()
