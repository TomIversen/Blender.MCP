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
