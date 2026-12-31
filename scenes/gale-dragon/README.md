# Gale Dragon

[Print STL](gale-dragon.stl) · [Editable Blender project](gale-dragon.blend) · [Still](gale-dragon.png) · [Builder](../../scripts/gale-dragon/build_scene.py) · [Checks](../../scripts/gale-dragon/inspect.py)

<img src="gale-dragon.png" alt="Bronze dragon landing on basalt columns with wings raised, foreclaws extended and tail curling upward" width="320">

Gale touches down on a small round plinth. Both hind feet and the tail anchor the figure. The STL contains a single solid, excluding the studio backdrop and bronze material.

## Printing

Gale was successfully 3D printed with supports. The supports were easy to remove after printing. The estimated print time was 5 hours 15 minutes.

Import the STL in millimetres at 100% scale. The figure spans **170.9 × 101.3 × 139.5 mm** (X, Y, Z). Leave the 67.2 mm diameter base flat on the bed. Allow extra space around the wings for supports.

For PLA with a 0.4 mm nozzle, try 0.16 mm layers, three walls and 15% infill. Enable organic supports. Inspect the wing scallops, chin, snout, raised claws, belly and tail in the layer preview. Some branches may need to start on the plinth. Remove supports carefully around the fingertips.

Both the saved mesh and the reimported STL passed the single-shell, winding, manifold and self-intersection checks. The model has 3,280 mm² of flat bed contact. Assuming uniform density, the centre of mass projects about 24 mm inside the bottom rim. Actual balance depends on infill and walls. The geometry check found 31 downward local minima above 0.2 mm.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) and [MCP setup](../../scripts/README.md#docker-mcp-builds). Run from the repository root with Blender 5.2.6 LTS.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py gale-dragon build
```

MCP calls `.\build.ps1 gale-dragon` to create `scenes/gale-dragon/gale-dragon-generated.blend`. It reopens the file and exports `gale-dragon-generated.stl` beside it if absent. Replace `build` with `check` to inspect existing generated files. Move all generated outputs together before rebuilding.

## Render the source

Render the generated Blender project to `scenes/gale-dragon/gale-dragon-generated.png` and check the still.

```powershell
.\render.ps1 gale-dragon -Format Still
.\verify.ps1 gale-dragon -Format Still
```

Build and save took 7.96 s inside Blender. Rendering the 1800 × 1600 still with Cycles CUDA took 8.24 s including Docker startup. Design and scripting time were untracked.

## Post-processing

Export a smaller image from the published PNG without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/gale-dragon
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/gale-dragon/gale-dragon.png -vf scale=900:800 -vframes 1 renders/gale-dragon/small.png
```
