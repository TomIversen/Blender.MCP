# A Frozen Pond at Blue Hour

A pair of skates rests on a snowy bank where curved skate marks catch the last light. Reeds sway and snow drifts across the pond.

<img src="frozen-pond-blue-hour.png" alt="Ice skates beside curved tracks on a blue-hour pond" width="320">

[Blender project](frozen-pond-blue-hour.blend) · [Still render](frozen-pond-blue-hour.png) · [Animation](frozen-pond-blue-hour.mp4)

The [build script](../../scripts/frozen-pond-blue-hour/build_scene.py) generates this scene. It covers the skates, curved ice scratches, distant spruce silhouettes, and animated reeds and flurries. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.8 s |
| Render the still at 1200 × 900 | 12.4 s |
| Render the 84-frame MP4 at 600 × 450 | 69.9 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation runs for 3.5 seconds and was rendered in Cycles with CUDA. Design and scripting time was untracked.
