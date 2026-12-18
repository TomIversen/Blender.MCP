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

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 lighthouse-in-sea-fog
```

Blender saves `scenes/lighthouse-in-sea-fog/lighthouse-in-sea-fog-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/lighthouse-in-sea-fog/lighthouse-in-sea-fog-generated.mp4`.

```powershell
.\render.ps1 lighthouse-in-sea-fog -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Cinematic` profile for extra contrast and a light vignette. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 lighthouse-in-sea-fog -Source Generated -Profile Cinematic
```

The result is `renders/lighthouse-in-sea-fog/lighthouse-in-sea-fog-generated-cinematic.mp4`. To grade an existing `scenes/lighthouse-in-sea-fog/lighthouse-in-sea-fog.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
