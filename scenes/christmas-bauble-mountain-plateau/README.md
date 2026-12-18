# A Christmas Bauble on the Mountain Plateau

A glossy red ornament lies half buried in windblown snow, with a small gnome and a boot trail beneath layered mountain ridges.

<img src="christmas-bauble-mountain-plateau.png" alt="A red ornament half buried in snow with a small gnome and angular mountain ridges" width="320">

[Blender project](christmas-bauble-mountain-plateau.blend) · [Still render](christmas-bauble-mountain-plateau.png)

The [build script](../../scripts/christmas-bauble-mountain-plateau/build_scene.py) generates this scene. It covers the reflective ornament, brass crown, stylized mountains, gnome, and bootprints. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.2 s |
| Render the still at 1200 × 900 | 38.4 s |

Times were measured in Blender 5.2.3. The build includes startup and save. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 christmas-bauble-mountain-plateau
```

Blender saves `scenes/christmas-bauble-mountain-plateau/christmas-bauble-mountain-plateau-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/christmas-bauble-mountain-plateau/christmas-bauble-mountain-plateau-generated.png`.

```powershell
.\render.ps1 christmas-bauble-mountain-plateau -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/christmas-bauble-mountain-plateau/christmas-bauble-mountain-plateau-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/christmas-bauble-mountain-plateau-graded.png
```

The result is `renders/christmas-bauble-mountain-plateau-graded.png`. To skip building and rendering, use `scenes/christmas-bauble-mountain-plateau/christmas-bauble-mountain-plateau.png` as the input after `-i`.
