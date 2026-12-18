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

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 frozen-pond-blue-hour
```

Blender saves `scenes/frozen-pond-blue-hour/frozen-pond-blue-hour-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/frozen-pond-blue-hour/frozen-pond-blue-hour-generated.mp4`.

```powershell
.\render.ps1 frozen-pond-blue-hour -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Winter` profile for cool shadows and warm highlights. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 frozen-pond-blue-hour -Source Generated -Profile Winter
```

The result is `renders/frozen-pond-blue-hour/frozen-pond-blue-hour-generated-winter.mp4`. To grade an existing `scenes/frozen-pond-blue-hour/frozen-pond-blue-hour.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
