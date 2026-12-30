# MuJoCo billiards task

## First milestone — open the scene

From the repository root, either planned command should open the same billiards table in the native MuJoCo viewer.

```powershell
uv run python scripts/view_scene.py
uv run python -m billiards.scene
```

Follow the [pick-place viewer](https://github.com/zeestfatima/pick-place-challenge/blob/main/scripts/view_scene.py). Use Python, uv and the CPU MuJoCo package. Build everything from local geometry so the scene opens offline after installation. No robot assets or task runtime should be required to inspect it.

- In `src/billiards/scene.py`, expose `build_scene_spec() -> mujoco.MjSpec`. Compose the table, balls, cue, lights and cameras there. Importing the module must never open a window.
- In the same module, `main()` compiles the spec, creates `MjData`, calls `mj_forward` and opens `mujoco.viewer.launch(model, data)`. Add a module entry point.
- Keep `scripts/view_scene.py` a thin wrapper calling that same main function. Configure the src package in `pyproject.toml` so both commands resolve it.
- Store the starting layout in the model defaults. Native reset should restore it without running task code.
- First acceptance check — open the viewer, orbit, zoom, unpause, perturb either ball with the mouse and reset. Both balls should start still, settle on the felt and rebound from rails. The cue should stay parked. Verify this before implementing shot logic.

## What the viewer should show

Start with a compact four-corner practice table, one white cue ball, one red object ball and a guided cue. The goal is to pocket the red ball in the marked corner with one strike while keeping the white ball on the table. Rail contacts are allowed. A robot arm is outside this first build.

Use metres and kilograms. Treat these as adjustable prototype defaults in a single scene configuration.

| Element | Proposed specification |
| --- | --- |
| Frame | Origin at felt center, long axis X, short axis Y, Z up. Felt surface at z = 0. |
| Bed | Green 1.20 × 0.60 m playing surface between cushion faces, 0.04 m thick. |
| Cushions | Four dark green rails with inner faces at x = ±0.60 and y = ±0.30. Height 0.040 m. End each rail 0.085 m before each corner. |
| Pockets | Cut the bed diagonally between adjacent rail ends at each corner. Use a convex octagonal bed mesh. Leave the cutouts open, with dark catch trays below and outer walls to contain falling balls. |
| Surround | Wood frame and legs, neutral floor and soft overhead lighting. Keep decorative geometry out of collision handling. Leave pocket openings visible. |
| Balls | Free-joint spheres, radius 0.0286 m, mass 0.17 kg each. Start centers at z = 0.0286 m. |
| Cue | Short guided practice cue with a wood shaft and a contrasting 0.006 m radius tip. Only the tip collides with the white ball. Park its surface 0.030 m behind the ball. |
| Cameras | Default elevated three-quarter view framing the full table. Add named overhead and low side cameras to check aim and tip height. |
| Target | Gold trim around the +X, +Y pocket. Use a noncolliding site at the mouth midpoint for alignment. |

### Starting shot

Place the white ball at (−0.24, −0.12) and the red ball at (0.20, 0.10) in the XY plane. Aim along (2, 1) toward the open corner at (0.60, 0.30). Set the tip at ball-center height. Use a 0.25 m shaft so the parked cue fits inside the rails. Check the full stroke for clearance in the overhead and side views.

## Second milestone — play one shot

Add `src/billiards/task.py` for shot state and event detection, and `scripts/play_shot.py` for the interactive loop. Reuse the exact scene builder. Run with `uv run python scripts/play_shot.py`. Use the [MuJoCo passive viewer](https://mujoco.readthedocs.io/en/stable/python.html#interactive-viewer) so the script can step physics, check contacts and synchronize the display.

1. **Ready.** Start at the fixed layout. Use A/D to adjust yaw by 1 degree, W/S to change cue speed by 0.1 m/s within 0.2–2.0 m/s, Enter to strike and R to reset. Print aim, speed and result in the terminal. Queue key events for the simulation loop.
2. **Strike.** Rotate the guide about the white ball before striking. Drive a slide joint along the cue axis, starting at 1.0 m/s for the first trial. Let physical tip contact transfer momentum. Retract after impact. Lock out further strikes until reset.
3. **Coast.** Check events at every physics step. Record distinct tip contacts, first white–red contact, pocket IDs and any ball leaving the table. Count sustained tip contact as one strike. Detect a pot when a ball center drops below z = −0.03 m inside a corner catch region. Latch each pot once.
4. **Resolve.** Wait until all balls still in play move slower than 0.01 m/s for 0.5 continuous seconds. Do not count a falling ball as settled. Report a timeout after 10 simulated seconds if unresolved. Reset clears events, timers, velocities and actuator commands.

### Outcomes

- **Success** requires one strike, white–red contact before the red ball drops into the marked pocket, and the white ball remaining on the bed through settling.
- **Foul** takes precedence over a pot. Report a scratch even if it happens after the red ball drops. Also flag a second strike or a ball escaping the table.
- **Miss** covers no ball contact, no pot or the red ball entering another pocket. Print the specific reason.

## Verification

- `tests/test_scene_smoke.py` — compile without a window, check named objects, step from rest for two seconds and verify less than 1 mm of horizontal drift. Reset and compare with starting poses.
- `tests/test_physics.py` — check straight rolling, head-on momentum transfer, rail rebound, a jaw graze and a clean drop into each corner. Start at a 0.001 s timestep and repeat at 0.0005 s. Compare outcomes and stopping distances. Tune cloth rolling resistance separately from rail and ball impacts.
- `tests/test_task.py` — replay a legal pot, miss, wrong pocket, late scratch, repeated strike and timeout. Verify reset after each. Calibrate the default speed against the actual scene before treating the opening shot as a guaranteed pot.
