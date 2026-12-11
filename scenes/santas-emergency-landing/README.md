# Santa's Emergency Landing

A red sleigh is stranded across a snowbank, with wrapped gifts scattered along its runner tracks. Santa digs beside the runner while a reindeer makes itself comfortable on a parcel. In the six-second animation, Santa leans on the shovel and the sleigh breaks loose, kicking up snow as it slides about one meter downhill.

<img src="santas-emergency-landing.png" alt="Santa, a red sleigh, and a reindeer perched on a wrapped gift among snowy spruce trees" width="320">

[Blender project](santas-emergency-landing.blend) · [Still render](santas-emergency-landing.png) · [Animation](santas-emergency-landing.mp4)

The [build script](../../scripts/santas-emergency-landing/build_scene.py) creates the winter diorama, models, and keyframed character and sleigh motion. See the [script guide](../../scripts/README.md#santas-emergency-landing) for build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 1.7 s |
| Render the still at 1200 × 900 | About 15 s |
| Render the 144-frame MP4 at 600 × 450 | About 2 min 17 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The video was rendered in Cycles with CUDA. Design, scripting, and iteration time was not tracked.
