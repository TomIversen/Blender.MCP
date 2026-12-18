# The Watchmaker's Bench

An open brass pocket watch rests on a worn work mat under a single warm desk lamp. The close-up shows the gear train, balance spring and ruby bearings. A detached bridge, loose screws, tweezers and a loupe sit beside the watch.

<img src="the-watchmakers-bench.png" alt="An open brass pocket watch with visible gears and ruby bearings beside steel tweezers and loose screws" width="320">

[Blender project](the-watchmakers-bench.blend) · [Still render](the-watchmakers-bench.png)

The [build script](../../scripts/the-watchmakers-bench/build_scene.py) creates the watch, tools, and procedural materials. The [script guide](../../scripts/README.md#the-watchmakers-bench) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 0.8 s |
| Render the still at 1400 × 1050 | 7.6 s |

Times were measured in Blender 5.2.3. The build includes startup and save. Cycles used CUDA for the still. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 the-watchmakers-bench
```

Blender saves `scenes/the-watchmakers-bench/the-watchmakers-bench-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/the-watchmakers-bench/the-watchmakers-bench-generated.png`.

```powershell
.\render.ps1 the-watchmakers-bench -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/the-watchmakers-bench/the-watchmakers-bench-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/the-watchmakers-bench-graded.png
```

The result is `renders/the-watchmakers-bench-graded.png`. To skip building and rendering, use `scenes/the-watchmakers-bench/the-watchmakers-bench.png` as the input after `-i`.
