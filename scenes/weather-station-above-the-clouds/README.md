# A Weather Station Above the Clouds

Cup anemometers turn beside a small summit shelter. The first warm light reaches the ridge as a drifting cloud bank uncovers a neighboring peak.

<img src="weather-station-above-the-clouds.png" alt="An instrument mast and weather station on a rocky sunrise ridge above a bank of clouds" width="320">

[Blender project](weather-station-above-the-clouds.blend) · [Still render](weather-station-above-the-clouds.png) · [Animation](weather-station-above-the-clouds.mp4)

The [build script](../../scripts/weather-station-above-the-clouds/build_scene.py) generates the scene. It covers the station and instruments, two rocky ridges, and the animated clouds and sunrise. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 6.5 s |
| Render the still at 1200 × 900 | 7.6 s |
| Render the 96-frame MP4 at 600 × 450 | 168.7 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. The animation runs for 4 seconds at 24 fps. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 weather-station-above-the-clouds
```

Blender saves `scenes/weather-station-above-the-clouds/weather-station-above-the-clouds-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/weather-station-above-the-clouds/weather-station-above-the-clouds-generated.mp4`.

```powershell
.\render.ps1 weather-station-above-the-clouds -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Cinematic` profile for extra contrast and a light vignette. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 weather-station-above-the-clouds -Source Generated -Profile Cinematic
```

The result is `renders/weather-station-above-the-clouds/weather-station-above-the-clouds-generated-cinematic.mp4`. To grade an existing `scenes/weather-station-above-the-clouds/weather-station-above-the-clouds.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
