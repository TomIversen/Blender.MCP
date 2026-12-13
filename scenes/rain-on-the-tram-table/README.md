# Rain on the Tram Table

A tram ticket and wet umbrella sit under the window. Rain slides down the glass as a passing streetcar sends warm reflections across the varnished tabletop.

<img src="rain-on-the-tram-table.png" alt="A tram ticket and burgundy umbrella on a table beneath a rainy window" width="320">

[Blender project](rain-on-the-tram-table.blend) · [Still render](rain-on-the-tram-table.png) · [Animation](rain-on-the-tram-table.mp4)

The [build script](../../scripts/rain-on-the-tram-table/build_scene.py) generates the scene. It covers the interior, rainy glass, streetcar rig, and its moving reflection lights. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 0.9 s |
| Render the still at 1200 × 900 | 5.5 s |
| Render the 96-frame MP4 at 600 × 450 | 125.7 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. The animation runs for 4 seconds at 24 fps. Design and scripting time was untracked.
