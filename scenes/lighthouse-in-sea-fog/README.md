# Lighthouse in Sea Fog

A lighthouse stands on a basalt headland at blue hour. A warm service door lights the wet landing. In the five-second loop, the rotating beam sweeps through the fog and briefly picks out a brass bell on a red buoy as it rocks offshore.

<img src="lighthouse-in-sea-fog.png" alt="A lighthouse beam crosses blue sea fog and illuminates a rocking red bell buoy" width="320">

[Blender project](lighthouse-in-sea-fog.blend) · [Still render](lighthouse-in-sea-fog.png) · [Animation](lighthouse-in-sea-fog.mp4)

The [build script](../../scripts/lighthouse-in-sea-fog/build_scene.py) creates the geometry, lights, water, and animation in Blender. The [script guide](../../scripts/README.md#lighthouse-in-sea-fog) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.0 s |
| Render the still at 1200 × 900 | 7.6 s |
| Render the 120-frame MP4 at 600 × 450 | 3 min 14.5 s |

Times were measured in Blender 5.2.3. The build includes startup and save. Cycles used CUDA for rendering. Design and scripting time was untracked.
