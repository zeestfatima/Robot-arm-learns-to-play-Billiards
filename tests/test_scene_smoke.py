import unittest
from itertools import product

import mujoco as mj
import numpy as np

from billiards.scene import RED, WHITE, build_scene_spec


class SceneTest(unittest.TestCase):
    def setUp(self):
        self.model = build_scene_spec().compile()
        self.data = mj.MjData(self.model)

    def test_rest(self):
        mj.mj_step(self.model, self.data, nstep=2000)
        np.testing.assert_allclose(self.data.body("cue_ball").xpos, WHITE, atol=.001)
        np.testing.assert_allclose(self.data.body("object_ball").xpos, RED, atol=.001)

    def test_rail_rebound(self):
        self.data.qvel[7] = 1
        mj.mj_step(self.model, self.data, nstep=400)
        self.assertLess(self.data.qvel[7], -.05)

    def test_open_corners(self):
        for i, j in product((-1, 1), repeat=2):
            with self.subTest(corner=(i, j)):
                mj.mj_resetData(self.model, self.data)
                self.data.qpos[7:9] = (.34*i, .17*j)
                self.data.qvel[6:8] = (i, .5*j)
                mj.mj_step(self.model, self.data, nstep=1000)
                self.assertLess(self.data.body("object_ball").xpos[2], -.2)
