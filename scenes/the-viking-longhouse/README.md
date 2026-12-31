# The Viking Longhouse

[Blender project](the-viking-longhouse.blend) · [Lifted roof](the-viking-longhouse.png) · [Assembled](the-viking-longhouse-assembled.png) · [Interior](the-viking-longhouse-interior.png) · [Brief](brief.md)

<img src="the-viking-longhouse.png" alt="A dragon-carved roof raised over a timber hall with round shields, benches and a stone hearth" width="320">

Two dragon heads guard the ridge. A woven band runs between them and repeats on the doorposts. Lift the roof to reveal eight posts, benches and a line of embers in the hearth. This is a stylized miniature. The Blender project opens with the roof raised. Set the parent object `Roof` to Z = 31 mm to seat it and choose the `Assembled` camera.

## Print and fit

| STL | Size in mm (X × Y × Z) | Orientation |
| --- | --- | --- |
| [Hall](the-viking-longhouse-hall.stl) | 162 × 82.3 × 34 | Foundation down |
| [Roof](the-viking-longhouse-roof.stl) | 191.7 × 87.1 × 62.7 | Eaves down, ridge up |
| [Wall corner](the-viking-longhouse-fit-hall.stl) | 36.6 × 26.7 × 12 | Flat cut down, stops up |
| [Roof corner](the-viking-longhouse-fit-roof.stl) | 41.1 × 30.5 × 8 | Eaves down |

Print the two test corners first at 100% with the same settings intended for the full model. Put them next to each other on the bed as separate objects. Fit the roof corner over both stops. It should rest on the rail and lift straight off without pressure. Keep all four files at the same scale. If needed, tune first-layer expansion before changing clearances. The full assembly measures approximately 192 × 87 × 94 mm. STL files carry no colours.

For PLA and a 0.4 mm nozzle, start with 0.16 mm layers, three walls and 12–15% infill. Inspect the door lintels, shield rims and dragon jaws for local supports. The [section check](../../scripts/the-viking-longhouse/layers.py) sampled the STL files at 0.16 mm intervals and flagged the largest layer extensions at the lintels and beneath the snouts. A printer-specific slicer and physical test print were unavailable.

Each reimported STL has one closed shell with no detected self-intersections. At the eight stops the measured side clearances ranged from 0.494 to 0.505 mm. The full assembly and both matching corner sections showed contact when lowered 0.05 mm below the seat and no interference at lifts of 0.015, 1.5 and 3.1 mm.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) and [MCP setup](../../scripts/README.md#docker-mcp-builds) for Blender 5.2.6 LTS. Run from the repository root.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-viking-longhouse build
```

MCP runs `.\build.ps1 the-viking-longhouse` to save `scenes/the-viking-longhouse/the-viking-longhouse-generated.blend`. The [builder](../../scripts/the-viking-longhouse/build_scene.py) keeps the components editable. The [inspector](../../scripts/the-viking-longhouse/inspect.py) reopens the project and fuses the geometry at 0.22 mm voxel resolution for export. It appends `-hall.stl`, `-roof.stl`, `-fit-hall.stl` and `-fit-roof.stl` to the generated stem. Move all generated files together before rebuilding.

## Render the source

The first command renders the raised roof to `scenes/the-viking-longhouse/the-viking-longhouse-generated.png`. The preview command adds `-assembled.png` and `-interior.png` to the same stem.

```powershell
.\render.ps1 the-viking-longhouse -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-viking-longhouse preview
.\verify.ps1 the-viking-longhouse -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-viking-longhouse check
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/the-viking-longhouse/the-viking-longhouse-generated.blend -P scripts/the-viking-longhouse/layers.py
```

Building and saving took 0.72 s in Blender, excluding mesh conversion and inspection. The main Cycles CUDA render took 8.16 s including Docker startup. The two extra views took 11.58 s together inside Blender. All three PNGs are 1800 × 1800. Design and scripting time were untracked.

## Post-processing

Make a smaller preview from the existing PNG without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/the-viking-longhouse
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/the-viking-longhouse/the-viking-longhouse.png -vf scale=800:800 -vframes 1 renders/the-viking-longhouse/small.png
```
