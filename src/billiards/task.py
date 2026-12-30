"""Aim, shoot once, then reset."""

from math import radians
from queue import SimpleQueue
from time import perf_counter, sleep

import glfw
import mujoco as mj

from billiards.scene import GAP, build_scene_spec


class Shot:
    def __init__(self):
        self.model = build_scene_spec().compile()
        self.data = mj.MjData(self.model)
        self.stroke = self.data.joint("stroke")
        self.yaw = self.data.joint("yaw")
        self.reset()

    def reset(self):
        mj.mj_resetData(self.model, self.data)
        self.angle = 0
        self.speed = 1.0
        self.fired = False
        self.result = None
        mj.mj_forward(self.model, self.data)

    def key(self, code):
        if code == glfw.KEY_R:
            self.reset()
        elif self.fired:
            return
        elif code in (glfw.KEY_LEFT, glfw.KEY_RIGHT):
            self.angle += 1 if code == glfw.KEY_LEFT else -1
            self.yaw.qpos[0] = radians(self.angle)
            mj.mj_forward(self.model, self.data)
        elif code in (glfw.KEY_UP, glfw.KEY_DOWN):
            change = .1 if code == glfw.KEY_UP else -.1
            self.speed = round(min(2., max(.2, self.speed + change)), 1)
        elif code in (glfw.KEY_ENTER, glfw.KEY_KP_ENTER):
            self.stroke.qvel[0] = self.speed
            self.fired = True

    def step(self):
        if not self.fired or self.result:
            return

        # Hold the aim and retract after 5 mm of follow-through.
        self.yaw.qpos[0] = radians(self.angle)
        self.yaw.qvel[0] = 0
        if self.stroke.qpos[0] >= GAP + .005:
            self.stroke.qvel[0] = -.6
        elif self.stroke.qpos[0] <= 0 and self.stroke.qvel[0] < 0:
            self.stroke.qpos[0] = self.stroke.qvel[0] = 0

        mj.mj_step(self.model, self.data)
        x, y, z = self.data.body("object_ball").xpos
        if self.data.body("cue_ball").xpos[2] < -.03:
            self.result = "Scratch"
        elif z < -.03:
            self.result = "Success" if x > 0 and y > 0 else "Wrong pocket"


def main():
    from mujoco import viewer

    shot = Shot()
    keys = SimpleQueue()
    controls = "Left/Right aim    Up/Down speed    Enter strike    R reset"
    print(controls)
    with viewer.launch_passive(shot.model, shot.data, key_callback=keys.put,
                               show_left_ui=False, show_right_ui=False) as window:
        previous = None
        last = perf_counter()
        while window.is_running():
            while not keys.empty():
                shot.key(keys.get())
            now = perf_counter()
            for _ in range(round(min(now - last, .05) / shot.model.opt.timestep)):
                shot.step()
            last = now

            status = shot.result or ("R to retry" if shot.fired else "Ready")
            text = f"{status}    Aim {shot.angle:+d} deg    Speed {shot.speed:.1f} m/s"
            if text != previous:
                print(text, flush=True)
                if hasattr(window, "set_texts"):
                    window.set_texts((None, None, text + "\n" + controls, ""))
                previous = text
            window.sync()
            sleep(.008)
