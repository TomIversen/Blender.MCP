# Matchbox Café

An open matchbox drawer holds a miniature café with a tiled espresso counter, two bistro tables, coffee cups, pastries, and plants. A glowing matchstick serves as the streetlamp outside.

<img src="matchbox-cafe.png" alt="A miniature caf&#233; in an open matchbox with a glowing matchstick streetlamp" width="320">

[Blender project](matchbox-cafe.blend) · [Still render](matchbox-cafe.png)

The scene was built via MCP. The [build script](../../scripts/matchbox-cafe/build_scene.py) creates the matchbox, café furniture, lettering, materials, lighting, and camera. See the [script guide](../../scripts/README.md#matchbox-café) to rebuild or render it.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 12.2–12.3 s |
| Render the still at 1200 × 1120 | About 14 s |

The build range is from two runs of Blender 5.2.3 in background mode, including startup and save. Design, scripting, and iteration time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 matchbox-cafe
```

Blender saves `scenes/matchbox-cafe/matchbox-cafe-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/matchbox-cafe/matchbox-cafe-generated.png`.

```powershell
.\render.ps1 matchbox-cafe -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/matchbox-cafe/matchbox-cafe-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/matchbox-cafe-graded.png
```

The result is `renders/matchbox-cafe-graded.png`. To skip building and rendering, use `scenes/matchbox-cafe/matchbox-cafe.png` as the input after `-i`.
