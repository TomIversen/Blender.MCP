# The Watchmaker's Bench

An open brass pocket watch rests on a worn work mat under a single warm desk lamp. The close-up shows the gear train, balance spring and ruby bearings. A detached bridge, loose screws, tweezers and a loupe sit beside the watch.

<img src="the-watchmakers-bench.png" alt="An open brass pocket watch with visible gears and ruby bearings beside steel tweezers and loose screws" width="320">

[Blender project](the-watchmakers-bench.blend) · [Still render](the-watchmakers-bench.png)

The [build script](../../scripts/the-watchmakers-bench/build_scene.py) creates the watch, tools, and procedural materials. The [script guide](../../scripts/README.md#the-watchmakers-bench) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 0.8 s |
| Render the still at 1400 × 1050 | 7.6 s |

Times were measured in Blender 5.2.3. The build includes startup and save. Cycles used CUDA for the still. Design and scripting time was untracked.
