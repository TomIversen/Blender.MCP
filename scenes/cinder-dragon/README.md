# Cinder Dragon

[Print STL](cinder-dragon.stl) · [Blender project](cinder-dragon.blend) · [Still](cinder-dragon.png) · [Builder](../../scripts/cinder-dragon/build_scene.py) · [Inspection](../../scripts/cinder-dragon/inspect.py)

<img src="cinder-dragon.png" alt="A copper-coloured sleeping dragon with folded wings, curled tail and a muzzle resting on its paws" width="320">

Cinder sleeps with its tail wrapped around its forepaws. The tucked hind leg carries the low wing tip. The body and tail sit directly on the bed. The studio floor is excluded from the STL.

## Printing

Import in millimetres at 100% scale, **105.9 × 94.9 × 61.4 mm**. Keep the flat underside on the bed. For PLA with a 0.4 mm nozzle, preview 0.16 mm layers, three walls and 12–15% infill with supports off. Check the chin and wing edges before printing. Add local supports only if needed.

The mesh and reimported STL each have one closed shell with consistent winding, no detected self-intersections and no downward-facing local minima above 0.2 mm. Bed contact is 5,956 mm². Above 0.2 mm, downward facets sloping more than 45° from vertical total 47.4 mm² versus 1,512.9 mm² on [Ember](../ember-dragon/README.md). This geometric comparison cannot predict filament use.

Cinder was successfully 3D printed without supports. The settings above are suggested starting points.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) and [MCP setup](../../scripts/README.md#docker-mcp-builds). From the repository root, use Blender 5.2.6 LTS through MCP.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py cinder-dragon build
```

This runs `.\build.ps1 cinder-dragon` to create `scenes/cinder-dragon/cinder-dragon-generated.blend`, reopens it and exports `cinder-dragon-generated.stl` beside it. Use `check` instead of `build` to inspect an existing build. Move all generated files together before a new build.

## Render the source

Render the generated project to `scenes/cinder-dragon/cinder-dragon-generated.png` and verify the still.

```powershell
.\render.ps1 cinder-dragon -Format Still
.\verify.ps1 cinder-dragon -Format Still
```

Build and save took 13.37 s inside Blender. The 1600 × 1600 Cycles CUDA render took 7.32 s including Docker startup. Design and scripting time were untracked.

## Post-processing

Create a smaller preview from the published PNG without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/cinder-dragon
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/cinder-dragon/cinder-dragon.png -vf scale=800:800 -vframes 1 renders/cinder-dragon/small.png
```
