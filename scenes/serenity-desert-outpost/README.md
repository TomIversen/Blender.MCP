# Serenity at a Desert Outpost

A rear-quarter camera follows the Firefly transport as both engines swivel downward. Five animated dust volumes drift past a line of cargo carts during liftoff.

<img src="serenity-desert-outpost.png" alt="Serenity on a desert apron at sunset with a glowing tail and parked cargo carts" width="320">

[Blender project](serenity-desert-outpost.blend) · [Still](serenity-desert-outpost.png) · [Local film](serenity-desert-outpost.mp4) · [Builder](../../scripts/serenity-desert-outpost/build_scene.py) · [Shared tools](../../scripts/flight_tools.py)

## Build with Docker

Use the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) for Blender 5.2.6 LTS. Run from the repository root with the generated names free.

```powershell
.\build.ps1 serenity-desert-outpost
```

The resulting file is `scenes/serenity-desert-outpost/serenity-desert-outpost-generated.blend`. To build and inspect through [MCP](../../scripts/README.md#docker-mcp-builds), use the following command instead.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py serenity-desert-outpost build
```

## Render the source

Render the generated project to `serenity-desert-outpost-generated.png` and `serenity-desert-outpost-generated.mp4` in the same folder. The [film check](../../scripts/check_flight.py) compares the opening frame to the still and exports twelve samples to `renders/serenity-desert-outpost/`.

```powershell
.\render.ps1 serenity-desert-outpost -Format Still
.\render.ps1 serenity-desert-outpost -Format Video
.\verify.ps1 serenity-desert-outpost
Get-Content -Raw scripts/check_flight.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/serenity-desert-outpost/serenity-desert-outpost-generated 12
```

The MCP build and readback took 7.34 s. Cycles CUDA rendered the 1920 × 1080 still in 9.25 s and the silent 960 × 540 film in 422.70 s (12 seconds, 288 frames at 24 fps). Times include Docker startup. Design and scripting time were not tracked.

## Post-processing

Grade the existing `scenes/serenity-desert-outpost/serenity-desert-outpost.mp4` without rebuilding. The export goes to `renders/serenity-desert-outpost/serenity-desert-outpost-cinematic.mp4`.

```powershell
.\postprocess.ps1 serenity-desert-outpost -Profile Cinematic
```
