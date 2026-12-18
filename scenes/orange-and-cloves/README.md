# Orange and Cloves

A half-studded orange, loose cloves, and curled peel on a worn wooden table in soft window light.

<img src="orange-and-cloves.png" alt="An orange partly covered in cloves, with loose cloves and curled peel on a wooden table" width="320">

[Blender project](orange-and-cloves.blend) · [Still render](orange-and-cloves.png)

The [build script](../../scripts/orange-and-cloves/build_scene.py) generates this scene. It covers procedural peel texture, modeled cloves, and a shallow-focus window-lit still. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.0 s |
| Render the still at 1200 × 900 | 14.5 s |

Times were measured in Blender 5.2.3. The build includes startup and save. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 orange-and-cloves
```

Blender saves `scenes/orange-and-cloves/orange-and-cloves-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/orange-and-cloves/orange-and-cloves-generated.png`.

```powershell
.\render.ps1 orange-and-cloves -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/orange-and-cloves/orange-and-cloves-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/orange-and-cloves-graded.png
```

The result is `renders/orange-and-cloves-graded.png`. To skip building and rendering, use `scenes/orange-and-cloves/orange-and-cloves.png` as the input after `-i`.
