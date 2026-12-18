# A Greenhouse After the Rain

A water drop hangs from the tip of a bent seedling leaf and refracts nearby greenhouse glazing. A shallow focus keeps the drop and leaf edge distinct from the misty greenhouse behind.

<img src="greenhouse-after-the-rain.png" alt="A rain drop hanging from a green seedling above a terracotta pot" width="320">

[Blender project](greenhouse-after-the-rain.blend) · [Still render](greenhouse-after-the-rain.png)

The [build script](../../scripts/greenhouse-after-the-rain/build_scene.py) generates the scene. It covers the modeled leaves and veins, damp potting soil, greenhouse, and refractive drop. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.4 s |
| Render the still at 1200 × 900 | 6.6 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 greenhouse-after-the-rain
```

Blender saves `scenes/greenhouse-after-the-rain/greenhouse-after-the-rain-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/greenhouse-after-the-rain/greenhouse-after-the-rain-generated.png`.

```powershell
.\render.ps1 greenhouse-after-the-rain -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/greenhouse-after-the-rain/greenhouse-after-the-rain-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/greenhouse-after-the-rain-graded.png
```

The result is `renders/greenhouse-after-the-rain-graded.png`. To skip building and rendering, use `scenes/greenhouse-after-the-rain/greenhouse-after-the-rain.png` as the input after `-i`.
