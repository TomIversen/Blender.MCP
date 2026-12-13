# A Printshop in Two Colors

A blank sheet on a hand-cranked proof press lifts to reveal a navy and vermilion railway poster. One ink layer sits slightly out of register.

<img src="printshop-in-two-colors.png" alt="A navy and vermilion railway poster on a proof press beside a wooden type case" width="320">

[Blender project](printshop-in-two-colors.blend) · [Still render](printshop-in-two-colors.png) · [Animation](printshop-in-two-colors.mp4)

The [build script](../../scripts/printshop-in-two-colors/build_scene.py) generates the scene. It covers the press and crank, lead type, moving roller, and two-layer poster reveal. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.5 s |
| Render the still at 1200 × 900 | 6.8 s |
| Render the 96-frame MP4 at 600 × 450 | 170.7 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. The animation runs for 4 seconds at 24 fps. Design and scripting time was untracked.
