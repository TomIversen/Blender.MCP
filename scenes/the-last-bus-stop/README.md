# The Last Bus Stop

A lone traveler waits beneath an amber streetlamp beside a snow-covered road at blue hour. A single trail of footprints leads to a glass shelter with an ash bench, timetable, and snow-covered roof. In the four-second animation, two headlights emerge from the darkness and sweep across the road as the bus pulls up.

<img src="the-last-bus-stop.png" alt="A lone traveler waits beside a glass bus shelter on a snowy roadside at blue hour" width="320">

[Blender project](the-last-bus-stop.blend) · [Still render](the-last-bus-stop.png) · [Bus approach animation](the-last-bus-stop.mp4)

The [build script](../../scripts/the-last-bus-stop/build_scene.py) generates the models, footprints, lighting, and camera. The [animation script](../../scripts/the-last-bus-stop/animate_scene.py) adds the bus, moving headlights, and wheel rotation. See the [script guide](../../scripts/README.md#the-last-bus-stop) for the build and render command.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 1.4 s |
| Render the still at 1200 × 900 | About 11 s |
| Render the 96-frame MP4 at 600 × 450 | About 1 min 20 s |

The build includes startup and save in Blender 5.2.3. Design, scripting, and iteration time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 the-last-bus-stop
```

Blender saves `scenes/the-last-bus-stop/the-last-bus-stop-generated.blend`. Move any previous `-generated` outputs before rebuilding. The wrapper enables the bus animation automatically.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/the-last-bus-stop/the-last-bus-stop-generated.mp4`.

```powershell
.\render.ps1 the-last-bus-stop -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Winter` profile for cool shadows and warm highlights. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 the-last-bus-stop -Source Generated -Profile Winter
```

The result is `renders/the-last-bus-stop/the-last-bus-stop-generated-winter.mp4`. To grade an existing `scenes/the-last-bus-stop/the-last-bus-stop.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
