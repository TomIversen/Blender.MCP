# Polar Night at the Quay

A single work lamp aboard a moored fishing boat lights a snowy quay. The boat rocks as ripples break up its reflection.

<img src="polar-night-at-the-quay.png" alt="A blue fishing boat with a warm work light beside a snowy quay" width="320">

[Blender project](polar-night-at-the-quay.blend) · [Still render](polar-night-at-the-quay.png) · [Animation](polar-night-at-the-quay.mp4)

The [build script](../../scripts/polar-night-at-the-quay/build_scene.py) generates this scene. It covers the hull and quay, the rocking boat, the moving water shader, and drifting snow. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 3.0 s |
| Render the still at 1200 × 900 | 13.6 s |
| Render the 96-frame MP4 at 600 × 450 | 78.0 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation runs for 4 seconds and was rendered in Cycles with CUDA. Design and scripting time was untracked.
