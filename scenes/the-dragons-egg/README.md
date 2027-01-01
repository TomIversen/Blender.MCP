# The Dragon's Egg

[Print STL](the-dragons-egg.stl) · [Editable Blender project](the-dragons-egg.blend) · [Painted preview](the-dragons-egg.png) · [Angled view](the-dragons-egg-angle.png) · [Single-colour STL preview](the-dragons-egg-single.png) · [Brief](brief.md)

<img src="the-dragons-egg.png" alt="Pip opens one amber eye and grips the cracked shell with two paws, a shard balanced between the horns" width="320">
<img src="the-dragons-egg-single.png" alt="Single-colour render of the reimported STL showing the recessed cracks, eyelids and claws" width="320">

Pip has just broken through the shell. The curved horns and round muzzle echo [Cinder](../cinder-dragon/README.md). The cap, claws and shell are fused to the hatchling. Blender uses a vertex colour layer called Paint. The STL carries geometry only.

## Printing

Import at 100% in millimetres, **79.7 × 83.8 × 102.5 mm** (X, Y, Z). Leave the flat foot on the bed. For PLA and a 0.4 mm nozzle, start with 0.16 mm layers, three walls and 10–15% infill. Preview with supports off and check the fingertips, eyelids and broken cap.

The saved mesh and the reimported STL each passed the single-shell, winding, manifold and self-intersection checks. The base has 3,029 mm² of flat contact. No downward-facing local minima were detected above 0.2 mm. Downward facets angled more than 45° from vertical cover 13.16 mm² above that height.

The [layer check](../../scripts/the-dragons-egg/layers.py) sampled 641 horizontal sections 0.16 mm apart on a 0.12 mm grid. Every occupied pixel above the first section had material within two pixels on each axis in the preceding section. A printer-specific slicer and a physical test print were unavailable.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) and [MCP setup](../../scripts/README.md#docker-mcp-builds). Run from the repository root with Blender 5.2.6 LTS.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-dragons-egg build
```

MCP runs `.\build.ps1 the-dragons-egg`. The [builder](../../scripts/the-dragons-egg/build_scene.py) creates `scenes/the-dragons-egg/the-dragons-egg-generated.blend`. The [inspector](../../scripts/the-dragons-egg/inspect.py) exports `the-dragons-egg-generated.stl` beside it if absent and checks the reimported file. Move all generated outputs together before rebuilding.

## Render the source

The saved project produces `the-dragons-egg-generated.png` in the scene directory. Preview mode renders the exported STL to `the-dragons-egg-generated-single.png`.

```powershell
.\render.ps1 the-dragons-egg -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-dragons-egg preview
.\verify.ps1 the-dragons-egg -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-dragons-egg check
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/the-dragons-egg/the-dragons-egg-generated.blend -P scripts/the-dragons-egg/layers.py
```

To refresh only the paint on the published mesh, start with the generated paths free. The second command renders both the front and raised views to `the-dragons-egg-generated.png` and `the-dragons-egg-generated-angle.png`.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/the-dragons-egg/the-dragons-egg.blend -P scripts/the-dragons-egg/build_scene.py -- --repaint
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T gpu scenes/the-dragons-egg/the-dragons-egg-generated.blend -P scripts/the-dragons-egg/paint_preview.py
```

Build and save took 14.08 s inside Blender. The initial painted 1600 × 1600 Cycles CUDA render took 7.99 s including Docker startup. The first paint revision took 3.17 s to save and 11.94 s to render both views. The single-colour view took 7.91 s through saving inside Blender, including STL import. Design and scripting time were untracked.

## Post-processing

Export a smaller copy from the published PNG without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/the-dragons-egg
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/the-dragons-egg/the-dragons-egg.png -vf scale=800:800 -vframes 1 renders/the-dragons-egg/small.png
```
