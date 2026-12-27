# USS Enterprise in Drydock

The refitted NCC-1701 sits in orbital bay 07. A yellow inspection pod crosses the bow and sweeps a searchlight over the underside of the saucer. The opening frame looks across the registry toward both nacelles. The exterior and dock are interpretations of the design from *Star Trek: The Motion Picture*.

<img src="enterprise-drydock.png" alt="Inspection pod passing the Enterprise under the work lights of orbital dock 07" width="320">

[Blender project](enterprise-drydock.blend) · [Still](enterprise-drydock.png) · [Local film](enterprise-drydock.mp4) · [Builder](../../scripts/enterprise-drydock/build_scene.py)

The name and registry are painted directly into the dorsal panel mesh. Edit the lettering in `paint_registry` in the builder. Move the ship with the empty in **00 Ship control**. **10 Inspection pod** contains the animated pod and its independently aimed spotlight. The camera moves throughout the shot. All materials and geometry are stored in the project.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image). From the repository root, with the generated names free, run the following command.

```powershell
.\build.ps1 enterprise-drydock
```

The output is `scenes/enterprise-drydock/enterprise-drydock-generated.blend`.

## Render the source

Both renders read the generated project and write the PNG and MP4 beside it with the same base name. The [motion check](../../scripts/enterprise-drydock/verify_motion.py) tests hull lettering, camera framing and spotlight aim. The [video check](../../scripts/enterprise-drydock/check_video.py) compares the still to frame one and writes twelve samples to `renders/enterprise-review/enterprise-drydock-generated-sheet.png`.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/enterprise-drydock/enterprise-drydock-generated.blend --python scripts/enterprise-drydock/verify_motion.py
.\render.ps1 enterprise-drydock -Format Still
.\render.ps1 enterprise-drydock -Format Video
.\verify.ps1 enterprise-drydock
Get-Content -Raw scripts/enterprise-drydock/check_video.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/enterprise-drydock/enterprise-drydock-generated
```

Blender 5.2.6 LTS built the project in 7.21 s. Cycles CUDA rendered the 1920 × 1080 still in 12.68 s and the silent 960 × 540 film in 513.20 s (288 frames at 24 fps, 12 seconds). Times include Docker startup. Design and scripting time were not tracked.

## Post-processing

To grade the existing `scenes/enterprise-drydock/enterprise-drydock.mp4` without rebuilding, run the following command. The export goes to `renders/enterprise-drydock/enterprise-drydock-cinematic.mp4`. Use `-Source Generated` for a fresh render with the generated suffix.

```powershell
.\postprocess.ps1 enterprise-drydock -Profile Cinematic
```
