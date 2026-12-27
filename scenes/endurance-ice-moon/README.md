# Endurance over an Ice Moon

Twelve numbered modules turn through 135 degrees around a view of a glacial moon. The camera stays fixed. Each observation window has a keyed highlight timed to its position on the ring.

<img src="endurance-ice-moon.png" alt="Endurance rotating around a blue crescent of ice" width="320">

[Blender project](endurance-ice-moon.blend) · [Still](endurance-ice-moon.png) · [Local film](endurance-ice-moon.mp4) · [Builder](../../scripts/endurance-ice-moon/build_scene.py) · [Shared tools](../../scripts/flight_tools.py)

## Build with Docker

Use the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) for Blender 5.2.6 LTS. Run from the repository root with the generated names free.

```powershell
.\build.ps1 endurance-ice-moon
```

The resulting file is `scenes/endurance-ice-moon/endurance-ice-moon-generated.blend`. To build and inspect through [MCP](../../scripts/README.md#docker-mcp-builds), use the following command instead.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py endurance-ice-moon build
```

## Render the source

Render the generated project to `endurance-ice-moon-generated.png` and `endurance-ice-moon-generated.mp4` in the same folder. The [film check](../../scripts/check_flight.py) compares the opening frame to the still and exports twelve samples to `renders/endurance-ice-moon/`.

```powershell
.\render.ps1 endurance-ice-moon -Format Still
.\render.ps1 endurance-ice-moon -Format Video
.\verify.ps1 endurance-ice-moon
Get-Content -Raw scripts/check_flight.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/endurance-ice-moon/endurance-ice-moon-generated 15
```

The MCP build and readback took 8.11 s. Cycles CUDA rendered the 1920 × 1080 still in 5.37 s and the silent 960 × 540 film in 129.47 s (15 seconds, 360 frames at 24 fps). Times include Docker startup. Design and scripting time were not tracked.

## Post-processing

Grade the existing `scenes/endurance-ice-moon/endurance-ice-moon.mp4` without rebuilding. The export goes to `renders/endurance-ice-moon/endurance-ice-moon-cinematic.mp4`.

```powershell
.\postprocess.ps1 endurance-ice-moon -Profile Cinematic
```
