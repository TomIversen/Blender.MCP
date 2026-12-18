# A Winter Morning Through the Kitchen Window

A steaming cup of coffee sits on a warm oak sill. Frost clings to the glass, and a neighbor lifts a shovel beneath a streetlamp as the sky starts to brighten.

<img src="winter-kitchen-window.png" alt="A steaming coffee cup on a frosted kitchen window sill with a neighbor shoveling snow outside" width="320">

[Blender project](winter-kitchen-window.blend) · [Coffee in focus](winter-kitchen-window.png) · [Garden in focus](winter-kitchen-window-garden.png)

The camera starts focused on the coffee and shifts focus to the neighbor by frame 48. The [build script](../../scripts/winter-kitchen-window/build_scene.py) creates the scene and the focus keyframes. The [render script](../../scripts/winter-kitchen-window/render_scene.py) exports both views.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 2 s |
| Render both stills at 1200 × 900 | About 30 s total |

Times were measured in Blender 5.2.3. The build includes startup and save. Design and scripting time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 winter-kitchen-window
```

Blender saves `scenes/winter-kitchen-window/winter-kitchen-window-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/winter-kitchen-window/winter-kitchen-window-generated.png`.

```powershell
.\render.ps1 winter-kitchen-window -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/winter-kitchen-window/winter-kitchen-window-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/winter-kitchen-window-graded.png
```

The result is `renders/winter-kitchen-window-graded.png`. To skip building and rendering, use `scenes/winter-kitchen-window/winter-kitchen-window.png` as the input after `-i`.
