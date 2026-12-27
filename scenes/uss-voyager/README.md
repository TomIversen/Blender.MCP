# USS Voyager

An editable exterior study of NCC-74656 based on three supplied views. The underside and heights are estimates. Move the empty in **00 Ship control** to reposition the ship. The studio collection includes plan, front and three-quarter cameras.

<img src="uss-voyager.png" alt="Voyager seen from above the starboard bow with illuminated warp nacelles" width="320">

[Blender project](uss-voyager.blend) · [Full still](uss-voyager.png) · [Builder](../../scripts/uss-voyager/build_scene.py)

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image). Run from the repository root with the generated names free.

```powershell
.\build.ps1 uss-voyager
```

The output is `scenes/uss-voyager/uss-voyager-generated.blend`. All geometry and materials are procedural. No external textures are needed.

## Render the source

Render the generated project to `scenes/uss-voyager/uss-voyager-generated.png` and verify it.

```powershell
.\render.ps1 uss-voyager -Format Still
.\verify.ps1 uss-voyager -Format Still
```

Blender 5.2.6 LTS took 3.88 s to build and 9.08 s to render the single 1920 × 1200 frame with Cycles CUDA, including Docker startup. Design and scripting time were not tracked.

## Post-processing

Export a smaller preview from the published PNG without rebuilding. Choose a fresh output name if the preview exists.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -loglevel error -n -i scenes/uss-voyager/uss-voyager.png -vf scale=960:-2 -vframes 1 renders/uss-voyager-preview.png
```
