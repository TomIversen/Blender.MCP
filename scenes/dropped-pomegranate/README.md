# A Dropped Pomegranate

A split pomegranate and its pith sit on pale limestone. A trail of translucent arils and a little juice lead from the fruit to a single foreground seed.

<img src="dropped-pomegranate.png" alt="Split pomegranate on pale stone with a trail of translucent red arils" width="320">

[Blender project](dropped-pomegranate.blend) · [Still render](dropped-pomegranate.png)

The [build script](../../scripts/dropped-pomegranate/build_scene.py) generates the scene. It covers the broken rind, individual arils, spilled juice, and floor-level camera. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 2.0 s |
| Render the still at 1200 × 900 | 9.0 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 dropped-pomegranate
```

Blender saves `scenes/dropped-pomegranate/dropped-pomegranate-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/dropped-pomegranate/dropped-pomegranate-generated.png`.

```powershell
.\render.ps1 dropped-pomegranate -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/dropped-pomegranate/dropped-pomegranate-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/dropped-pomegranate-graded.png
```

The result is `renders/dropped-pomegranate-graded.png`. To skip building and rendering, use `scenes/dropped-pomegranate/dropped-pomegranate.png` as the input after `-i`.
