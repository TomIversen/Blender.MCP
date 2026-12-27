# Nostromo on the Night Shift

A suspended inspection cage descends past a bank of coolant pipes and a seven-nozzle drive. Animated vapor catches the light as the camera pulls back. The tug is modeled for a close view of its stern.

<img src="nostromo-night-shift.png" alt="Yellow maintenance cage beside the engines of Nostromo" width="320">

[Blender project](nostromo-night-shift.blend) · [Still](nostromo-night-shift.png) · [Local film](nostromo-night-shift.mp4) · [Builder](../../scripts/nostromo-night-shift/build_scene.py) · [Shared tools](../../scripts/flight_tools.py)

## Build with Docker

Use the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) for Blender 5.2.6 LTS. Run from the repository root with the generated names free.

```powershell
.\build.ps1 nostromo-night-shift
```

The resulting file is `scenes/nostromo-night-shift/nostromo-night-shift-generated.blend`. To build and inspect through [MCP](../../scripts/README.md#docker-mcp-builds), use the following command instead.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py nostromo-night-shift build
```

## Render the source

Render the generated project to `nostromo-night-shift-generated.png` and `nostromo-night-shift-generated.mp4` in the same folder. The [film check](../../scripts/check_flight.py) compares the opening frame to the still and exports twelve samples to `renders/nostromo-night-shift/`.

```powershell
.\render.ps1 nostromo-night-shift -Format Still
.\render.ps1 nostromo-night-shift -Format Video
.\verify.ps1 nostromo-night-shift
Get-Content -Raw scripts/check_flight.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/nostromo-night-shift/nostromo-night-shift-generated 10
```

The MCP rebuild and readback took 7.62 s. The project now has raised lettering anchored to the ship and lift plates. The still and film retain the original lettering. Cycles CUDA rendered the 1920 × 1080 still in 13.85 s and the silent 960 × 540 film in 322.29 s (10 seconds, 240 frames at 24 fps). Times include Docker startup. Design and scripting time were not tracked.

## Post-processing

Grade the existing `scenes/nostromo-night-shift/nostromo-night-shift.mp4` without rebuilding. The export goes to `renders/nostromo-night-shift/nostromo-night-shift-cinematic.mp4`.

```powershell
.\postprocess.ps1 nostromo-night-shift -Profile Cinematic
```
