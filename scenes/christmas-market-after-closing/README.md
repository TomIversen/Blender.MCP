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
