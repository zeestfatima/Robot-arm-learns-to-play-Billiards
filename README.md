# Billiards Task
Barebones sim of task set up in Mujoco.
Run from the repository root with uv and Python 3.11 or newer.

```powershell
uv run python scripts/play_shot.py
```

Use Left/Right to aim, Up/Down to adjust speed, Enter to shoot and R to reset.
Try Enter at the default settings to pocket the red ball in the marked corner.

The first ball to drop below the bed ends the shot. White scores a scratch.
Red scores success in the marked corner or a wrong pocket elsewhere. If
neither drops, press R whenever you want to retry. Only the cue tip collides
with the white ball, so the shaft can cross rails at wide angles.

[scene.py](src/billiards/scene.py) builds the table, balls and cue.
[task.py](src/billiards/task.py) handles controls, simulation and scoring.

Inspect the same scene without shot controls with
`uv run python scripts/view_scene.py`. Run the tests with
`uv run python -m unittest discover -s tests -v`.
