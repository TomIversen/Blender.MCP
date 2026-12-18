# Cabin in a Snow Globe

A warmly lit timber cabin sits among snow-covered spruce trees inside a glass globe on a brass-trimmed base. Falling snow and a full camera orbit form an eight-second loop at 24 fps.

<img src="snow-globe-cabin.png" alt="An illuminated cabin and snow-covered spruce trees inside a glass snow globe" width="320">

[Blender project](snow-globe-cabin.blend) · [Still render](snow-globe-cabin.png) · [Animation](snow-globe-cabin.mp4)

The scene was built via MCP. The [build script](../../scripts/snow-globe/build_scene.py) creates the models, materials, lighting, and camera, then runs the [animation script](../../scripts/snow-globe/animate_scene.py). See the [script guide](../../scripts/README.md#cabin-in-a-snow-globe) to rebuild or render it.

| Step | Measured time |
| --- | --- |
| Build and save the animated Blender file | 1.9–2.0 s |
| Render the still at 1000 × 1120 | About 18 s |
| Render the 192-frame MP4 at 600 × 672 | About 5 min 30 s |

The build range is from two runs of Blender 5.2.3 in background mode, including startup and save. The video was rendered in Cycles with CUDA. Design, scripting, and iteration time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 snow-globe
```

Blender saves `scenes/snow-globe/snow-globe-cabin-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/snow-globe/snow-globe-cabin-generated.mp4`.

```powershell
.\render.ps1 snow-globe -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Miniature` profile for soft highlights and richer colours. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 snow-globe -Source Generated -Profile Miniature
```

The result is `renders/snow-globe/snow-globe-cabin-generated-miniature.mp4`. To grade an existing `scenes/snow-globe/snow-globe-cabin.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
