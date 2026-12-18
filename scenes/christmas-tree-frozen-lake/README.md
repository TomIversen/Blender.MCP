# The Christmas Tree on the Frozen Lake

The camera glides from a red ornament on the shore to a lone decorated spruce, with colored lights reflected on the ice.

<img src="christmas-tree-frozen-lake.png" alt="A lit Christmas tree and its reflection on a dark frozen lake" width="320">

[Blender project](christmas-tree-frozen-lake.blend) · [Still render](christmas-tree-frozen-lake.png) · [Animation](christmas-tree-frozen-lake.mp4)

The [build script](../../scripts/christmas-tree-frozen-lake/build_scene.py) generates this scene. It covers the shore ornament, layered spruce, lights and reflections, frozen lake, and animated camera glide. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 2.6 s |
| Render the still at 1200 × 900 | 12.2 s |
| Render the 96-frame MP4 at 600 × 450 | 170.1 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation runs for 4 seconds and was rendered in Cycles with CUDA. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 christmas-tree-frozen-lake
```

Blender saves `scenes/christmas-tree-frozen-lake/christmas-tree-frozen-lake-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/christmas-tree-frozen-lake/christmas-tree-frozen-lake-generated.mp4`.

```powershell
.\render.ps1 christmas-tree-frozen-lake -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Winter` profile for cool shadows and warm highlights. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 christmas-tree-frozen-lake -Source Generated -Profile Winter
```

The result is `renders/christmas-tree-frozen-lake/christmas-tree-frozen-lake-generated-winter.mp4`. To grade an existing `scenes/christmas-tree-frozen-lake/christmas-tree-frozen-lake.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
