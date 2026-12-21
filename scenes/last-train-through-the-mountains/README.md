# The Last Train Through the Mountains

A coal-fired locomotive pulls claret coaches across a curved granite viaduct at dusk. Look through the arch ahead of the engine to see the waterfall below the track.

<img src="last-train-through-the-mountains.png" alt="A black steam locomotive crossing a stone viaduct beside a waterfall in an autumn valley" width="320">

[Blender project](last-train-through-the-mountains.blend) · [4K still](last-train-through-the-mountains.png) · [Builder](../../scripts/last-train-through-the-mountains/build_scene.py)

The train is posed for one frame for visual review. The [scene brief](brief.md) describes the next round of detail work and the proposed 45-second film.

## Build with Docker

Use the [WSL2 and Docker setup](../../docker/README.md#headless-blender-in-wsl2) with Blender 5.2.6 LTS. From the repository root run

```powershell
.\build.ps1 last-train-through-the-mountains
```

The builder creates `scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.blend`. Move previous generated outputs aside before rebuilding. All geometry and materials are procedural. The locomotive, tender and coaches are separate meshes in the Mountain express collection. The steam and spray use static noise volumes.

## Render the source

To render the generated project and verify its matching `-generated.png` in the same directory, run

```powershell
.\render.ps1 last-train-through-the-mountains -Format Still
.\verify.ps1 last-train-through-the-mountains -Format Still
```

The 3840 × 2160 still uses Cycles on a Quadro RTX 4000 with CUDA and a 40-sample limit. The final build took 4.42 seconds and the render took 478.55 seconds, including Docker startup. Design and scripting time was not tracked.

## Post-processing

Use the [Docker FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to make a 1080p copy of the existing still without rebuilding. The original stays unchanged.

```powershell
New-Item -ItemType Directory -Force renders/last-train-through-the-mountains
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/last-train-through-the-mountains/last-train-through-the-mountains.png -vf scale=1920:1080:flags=lanczos -update 1 renders/last-train-through-the-mountains/preview.png
```
