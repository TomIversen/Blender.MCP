# An Old Mill Under the Floorboards

A timber mill in cutaway exposes a waterwheel, wooden gears, millstones, and a chute that drops flour into an open sack.

<img src="old-mill-under-the-floorboards.png" alt="A timber mill cutaway with a wooden waterwheel, exposed gears, and a flour sack" width="320">

[Blender project](old-mill-under-the-floorboards.blend) · [Still render](old-mill-under-the-floorboards.png) · [Animation](old-mill-under-the-floorboards.mp4)

The [build script](../../scripts/old-mill-under-the-floorboards/build_scene.py) generates the scene. It covers the cutaway building, moving waterwheel and gears, millstones, and flour stream. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.7 s |
| Render the still at 1200 × 900 | 7.3 s |
| Render the 96-frame MP4 at 600 × 450 | 177.9 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. The animation runs for 4 seconds at 24 fps. Design and scripting time was untracked.
