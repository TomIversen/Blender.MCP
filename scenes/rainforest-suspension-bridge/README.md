# The Rainforest Suspension Bridge

<img src="rainforest-suspension-bridge.png" alt="A timber suspension bridge curves across a misty rainforest gorge, with a waterfall behind it and two toucans at the far landing" width="320">

A tree frog perches on a broad leaf after a shower. The camera slips past a timber post and follows an orange leaf over the edge of the bridge. As the gorge opens up, look for two toucans on the far bank. One takes flight in the last three seconds.

[Blender project](rainforest-suspension-bridge.blend) · [Still](rainforest-suspension-bridge.png) · [Local film](rainforest-suspension-bridge.mp4) · [Brief](brief.md) · [Scripts](../../scripts/rainforest-suspension-bridge/) · [Build instructions](../../scripts/README.md#the-rainforest-suspension-bridge)

Frame 289 is the still composition. Scrub from frame 1 for the frog, 145 for the falling leaf and 365 for the takeoff. The 42 m crossing uses a lattice for lateral sway. The foliage is grouped by material, with separate collections for the frog, leaf and birds. Animated shader textures create moving mist and falling water. The film is silent. MP4 files are ignored by Git and can be regenerated locally.

## Production

Blender 5.2.5 LTS, Cycles CUDA on a Quadro RTX 4000 with OptiX denoising. Both outputs are 1920 × 1080. The H.264 film runs for 18 seconds at 24 fps (432 frames).

| Step | Elapsed time |
| --- | ---: |
| Build and save | 6.06 s |
| PNG at frame 289 | 7.76 s |
| MP4 | 45 min 21.77 s |

Measured times include Blender startup for each command. Design and scripting time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 rainforest-suspension-bridge
```

Blender saves `scenes/rainforest-suspension-bridge/rainforest-suspension-bridge-generated.blend`. Move any previous `-generated` outputs before rebuilding.

The Docker build uses OpenImageDenoise when OptiX is unavailable. For full-resolution film exports, follow the [scene-specific render instructions](../../scripts/README.md#the-rainforest-suspension-bridge).

## Render the source

Use the scene renderer with CUDA for the full 1920 × 1080 film. Skip this step if you already have `scenes/rainforest-suspension-bridge/rainforest-suspension-bridge-generated.mp4`.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T gpu scenes/rainforest-suspension-bridge/rainforest-suspension-bridge-generated.blend --python scripts/rainforest-suspension-bridge/render.py -- scenes/rainforest-suspension-bridge/rainforest-suspension-bridge-generated.mp4
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Cinematic` profile for extra contrast and a light vignette. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 rainforest-suspension-bridge -Source Generated -Profile Cinematic
```

The result is `renders/rainforest-suspension-bridge/rainforest-suspension-bridge-generated-cinematic.mp4`. To grade an existing `scenes/rainforest-suspension-bridge/rainforest-suspension-bridge.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
