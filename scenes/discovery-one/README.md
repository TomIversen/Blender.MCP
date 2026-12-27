# Discovery One in Profile

The shot starts with the command sphere against the dark side of an ochre planet. The camera arcs out to the antenna cluster, tracks past the cargo pods and closes in on the bridge windows.

<img src="discovery-one.png" alt="Discovery One crossing the shadow of an ochre planet" width="320">

[Blender project](discovery-one.blend) · [Still](discovery-one.png) · [Local film](discovery-one.mp4) · [Builder](../../scripts/discovery-one/build_scene.py) · [Shared tools](../../scripts/flight_tools.py)

## Build with Docker

Use the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) for Blender 5.2.6 LTS. Run from the repository root with the generated names free.

```powershell
.\build.ps1 discovery-one
```

The resulting file is `scenes/discovery-one/discovery-one-generated.blend`. To build and inspect through [MCP](../../scripts/README.md#docker-mcp-builds), use the following command instead.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py discovery-one build
```

## Render the source

Render the generated project to `discovery-one-generated.png` and `discovery-one-generated.mp4` in the same folder. The [film check](../../scripts/check_flight.py) compares the opening frame to the still and exports twelve samples to `renders/discovery-one/`.

```powershell
.\render.ps1 discovery-one -Format Still
.\render.ps1 discovery-one -Format Video
.\verify.ps1 discovery-one
Get-Content -Raw scripts/check_flight.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/discovery-one/discovery-one-generated 20
```

The MCP build and readback took 8.31 s. Cycles CUDA rendered the 1920 × 1080 still in 6.96 s and the silent 960 × 540 film in 161.30 s (20 seconds, 480 frames at 24 fps). Times include Docker startup. Design and scripting time were not tracked.

## Post-processing

Grade the existing `scenes/discovery-one/discovery-one.mp4` without rebuilding. The export goes to `renders/discovery-one/discovery-one-cinematic.mp4`.

```powershell
.\postprocess.ps1 discovery-one -Profile Cinematic
```
