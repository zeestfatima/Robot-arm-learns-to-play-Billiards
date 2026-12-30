import unittest

import glfw
import numpy as np

from billiards.task import Shot


class ShotTest(unittest.TestCase):
    def setUp(self):
        self.shot = Shot()

    def test_strike_pot_and_reset(self):
        s = self.shot
        s.key(glfw.KEY_ENTER)
        np.testing.assert_array_equal(s.data.qvel[:12], 0)
        for _ in range(20):
            s.step()
        self.assertAlmostEqual(s.stroke.qpos[0], .02)
        for _ in range(30):
            s.step()
        self.assertGreater(s.data.qvel[0], .1)
        for _ in range(3000):
            s.step()
        self.assertEqual(s.result, "Success")
        self.assertEqual(s.stroke.qpos[0], 0)
        s.key(glfw.KEY_R)
        np.testing.assert_array_equal(s.data.qpos, s.model.qpos0)
        np.testing.assert_array_equal(s.data.qvel, 0)
        self.assertFalse(s.fired)
        self.assertIsNone(s.result)

    def test_aim_and_scratch(self):
        s = self.shot
        for _ in range(7):
            s.key(glfw.KEY_LEFT)
        s.key(glfw.KEY_ENTER)
        for _ in range(3000):
            s.step()
        self.assertEqual(s.result, "Scratch")

    def test_miss_and_retry(self):
        s = self.shot
        for _ in range(10):
            s.key(glfw.KEY_DOWN)
        self.assertEqual(s.speed, .2)
        s.key(glfw.KEY_ENTER)
        for _ in range(3000):
            s.step()
        self.assertIsNone(s.result)
        s.key(glfw.KEY_R)
        s.key(glfw.KEY_RIGHT)
        s.key(glfw.KEY_UP)
        self.assertEqual((s.angle, s.speed), (-1, 1.1))
