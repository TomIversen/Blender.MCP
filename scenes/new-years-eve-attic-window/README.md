# New Year's Eve from an Attic Window

From a dark timber attic, a small window looks over snow-covered rooftops. Four fireworks light the frame and beams in bursts of color.

<img src="new-years-eve-attic-window.png" alt="Fireworks light the wooden frame of an attic window above snowy rooftops" width="320">

[Blender project](new-years-eve-attic-window.blend) · [Still render](new-years-eve-attic-window.png) · [Animation](new-years-eve-attic-window.mp4)

The [build script](../../scripts/new-years-eve-attic-window/build_scene.py) generates this scene. It covers the town and timber attic, animated bursts, and color flashes on the wood. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 2.4 s |
| Render the still at 1200 × 900 | 40.3 s |
| Render the 96-frame MP4 at 600 × 450 | 158.1 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation runs for 4 seconds and was rendered in Cycles with CUDA. Design and scripting time was untracked.
