# The Christmas Market After Closing

Four shuttered wooden stalls line a snowy lane beneath strings of warm lights. A single trail of boot prints leads to a red knitted mitten. The five-second camera move follows the prints and ends in the pool of light around the mitten.

<img src="christmas-market-after-closing.png" alt="Closed Christmas market stalls and hanging lights frame boot prints leading to a red mitten in the snow" width="320">

[Blender project](christmas-market-after-closing.blend) · [Still render](christmas-market-after-closing.png) · [Camera animation](christmas-market-after-closing.mp4)

The [build script](../../scripts/christmas-market-after-closing/build_scene.py) creates the wooden stalls, sculpted boot impressions, lighting, and camera move. See the [script guide](../../scripts/README.md#the-christmas-market-after-closing) for build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 3.1 s |
| Render the still at 1200 × 960 | About 25 s |
| Render the 120-frame MP4 at 600 × 480 | About 2 min 21 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation was rendered in Cycles with CUDA. Design and scripting time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 christmas-market-after-closing
```

Blender saves `scenes/christmas-market-after-closing/christmas-market-after-closing-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/christmas-market-after-closing/christmas-market-after-closing-generated.mp4`.

```powershell
.\render.ps1 christmas-market-after-closing -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Winter` profile for cool shadows and warm highlights. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 christmas-market-after-closing -Source Generated -Profile Winter
```

The result is `renders/christmas-market-after-closing/christmas-market-after-closing-generated-winter.mp4`. To grade an existing `scenes/christmas-market-after-closing/christmas-market-after-closing.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
