# Ember Dragon

[Print STL](ember-dragon.stl) · [Editable Blender project](ember-dragon.blend) · [Studio still](ember-dragon.png) · [Builder](../../scripts/ember-dragon/build_scene.py) · [Sculpting tools](../../scripts/ember-dragon/field.py) · [Mesh checks](../../scripts/ember-dragon/inspect.py)

<img src="ember-dragon.png" alt="Jade dragon hatchling sitting on a round plinth with swept horns, ribbed wings and a curled tail" width="320">

The wings, tail, toes and stepped base form a single solid. Edit the mesh in Sculpt Mode or change the shapes in the builder. The studio floor and jade finish appear only in Blender and the preview.

## Printing

Import the binary STL in millimetres at 100% scale. Check for **111.6 × 93.9 × 108.5 mm** (X, Y, Z) and keep the flat circular base on the bed. For FDM with PLA and a 0.4 mm nozzle, start with 0.16 mm layers, three walls and 15% infill. Preview organic supports under the wings, chin and ears. Check the underside of the tail and horn tips in the slicer before printing.

The reopened Blender mesh and the reimported STL each passed the single-shell, manifold, winding, triangle area, self-intersection and flat-base checks. The enclosed volume is 203.6 cm³ before slicing. No physical print or printer-specific slicing test was performed.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) and [MCP setup](../../scripts/README.md#docker-mcp-builds). From the repository root, use the following command to build, reopen, export and check the model in Blender 5.2.6 LTS.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py ember-dragon build
```

The MCP build calls `.\build.ps1 ember-dragon` and creates `scenes/ember-dragon/ember-dragon-generated.blend`. The inspection step exports `scenes/ember-dragon/ember-dragon-generated.stl` if absent. Move all generated files together before rebuilding. To repeat the checks on an existing build, replace `build` with `check`.

## Render the source

Render the generated project to `scenes/ember-dragon/ember-dragon-generated.png` and verify it.

```powershell
.\render.ps1 ember-dragon -Format Still
.\verify.ps1 ember-dragon -Format Still
```

Building and saving took 7.65 s inside Blender. The 1600 × 1600 Cycles CUDA render at 32 samples took 7.57 s including Docker startup. Design and scripting time were untracked.

## Post-processing

Make a smaller preview from the published PNG without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/ember-dragon
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/ember-dragon/ember-dragon.png -vf scale=800:800 -vframes 1 renders/ember-dragon/small.png
```
