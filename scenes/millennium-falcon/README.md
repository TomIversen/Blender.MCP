# Millennium Falcon

An editable exterior modeled from six [Starship Modeler photographs](https://www.starshipmodeler.com/starwars/smith_sw.htm) of the classic studio miniature. The photographs show the top, front, two underside angles, cockpit and rear machinery. Dimensions and hidden surfaces are approximate. The procedural finishes require no reference files.

<img src="millennium-falcon.png" alt="Weathered Millennium Falcon with a round dish, starboard cockpit and twin forward mandibles" width="320">

[Blender project](millennium-falcon.blend) · [Full still](millennium-falcon.png) · [Builder](../../scripts/millennium-falcon/build_scene.py)

Move the **Millennium Falcon** empty in **00 • Flight control** to transform the ship. The studio contains five cameras covering the front, top, underside, stern and three-quarter view.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image). Run from the repository root with the generated names free.

```powershell
.\build.ps1 millennium-falcon
```

The output is `scenes/millennium-falcon/millennium-falcon-generated.blend`.

## Render the source

Render that project to `scenes/millennium-falcon/millennium-falcon-generated.png` and verify it.

```powershell
.\render.ps1 millennium-falcon -Format Still
.\verify.ps1 millennium-falcon -Format Still
```

Blender 5.2.6 LTS took 4.19 s to build and 12.16 s to render a single 2000 × 1400 frame using Cycles CUDA, including Docker startup. Design and scripting time were not tracked.

## Post-processing

Use the Docker FFmpeg service to export a smaller copy of the existing still without rebuilding. Choose a new output name for repeated runs.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -loglevel error -n -i scenes/millennium-falcon/millennium-falcon.png -vf scale=960:-2 -vframes 1 renders/millennium-falcon-preview.png
```
