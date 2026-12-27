# X-wing at First Light

Red Five lifts off from a wet landing apron at dawn. The low camera starts opposite the four intakes and follows the fighter as its skids retract and the wings open. Expanding rings distort the red markings reflected in the puddles.

<img src="x-wing-at-first-light.png" alt="Red Five and its reflection between hangars and runway lamps at dawn" width="320">

[Blender project](x-wing-at-first-light.blend) · [Still](x-wing-at-first-light.png) · [Local film](x-wing-at-first-light.mp4) · [Builder](../../scripts/x-wing-at-first-light/build_scene.py)

The **Red Five** empty controls flight. Each wing rotates about its own hinge, and the main struts follow the lower wings. The **Downwash** and **Outward wave phase** nodes in the rainwater material animate the ripple normals. All geometry and materials are procedural.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image). From the repository root, with the generated names free, run the following command.

```powershell
.\build.ps1 x-wing-at-first-light
```

The output is `scenes/x-wing-at-first-light/x-wing-at-first-light-generated.blend`.

## Render the source

Both renders read the generated project and write the PNG and MP4 beside it with the same base name. The [motion check](../../scripts/x-wing-at-first-light/verify_motion.py) checks ground contact, gear retraction, wing angles, camera framing and the downwash setting. The [video check](../../scripts/x-wing-at-first-light/check_video.py) compares the still to frame one and writes twelve samples to `renders/x-wing-review/x-wing-at-first-light-generated-sheet.png`.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/x-wing-at-first-light/x-wing-at-first-light-generated.blend --python scripts/x-wing-at-first-light/verify_motion.py
.\render.ps1 x-wing-at-first-light -Format Still
.\render.ps1 x-wing-at-first-light -Format Video
.\verify.ps1 x-wing-at-first-light
Get-Content -Raw scripts/x-wing-at-first-light/check_video.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/x-wing-at-first-light/x-wing-at-first-light-generated
```

Blender 5.2.6 LTS built the project in 3.14 s. Cycles CUDA rendered the 1920 × 1080 still in 13.74 s and the silent 960 × 540 film in 265.94 s (192 frames at 24 fps, 8 seconds). Times include Docker startup. Design and scripting time were not tracked.

## Post-processing

To grade the existing `scenes/x-wing-at-first-light/x-wing-at-first-light.mp4` without rebuilding, run the following command. The export goes to `renders/x-wing-at-first-light/x-wing-at-first-light-cinematic.mp4`. Use `-Source Generated` for a fresh render with the generated suffix.

```powershell
.\postprocess.ps1 x-wing-at-first-light -Profile Cinematic
```
