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

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 old-mill-under-the-floorboards
```

Blender saves `scenes/old-mill-under-the-floorboards/old-mill-under-the-floorboards-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/old-mill-under-the-floorboards/old-mill-under-the-floorboards-generated.mp4`.

```powershell
.\render.ps1 old-mill-under-the-floorboards -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Vintage` profile for muted colours and stronger grain. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 old-mill-under-the-floorboards -Source Generated -Profile Vintage
```

The result is `renders/old-mill-under-the-floorboards/old-mill-under-the-floorboards-generated-vintage.mp4`. To grade an existing `scenes/old-mill-under-the-floorboards/old-mill-under-the-floorboards.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
