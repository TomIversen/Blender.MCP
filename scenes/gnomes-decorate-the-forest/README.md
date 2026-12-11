# The Gnomes Decorate the Forest

Three gnomes bring a string of lights into a snowy clearing on a small sled. One steadies the ladder, one gets tangled in the cord, and the third places the star. The five-second animation starts by the light of a work lantern and ends with the tree illuminating the surrounding snow.

<img src="gnomes-decorate-the-forest.png" alt="Three gnomes, a cedar sled and a ladder beside a snowy spruce illuminated by Christmas lights" width="320">

[Blender project](gnomes-decorate-the-forest.blend) · [Still render](gnomes-decorate-the-forest.png) · [Tree-lighting animation](gnomes-decorate-the-forest.mp4)

The [build script](../../scripts/gnomes-decorate-the-forest/build_scene.py) creates the terrain, gnomes, props, and animation. See the [script guide](../../scripts/README.md#the-gnomes-decorate-the-forest) for build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 1.8 s |
| Render the still at 1200 × 1000 | About 16 s |
| Render the 120-frame MP4 at 600 × 500 | About 1 min 53 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation was rendered in Cycles with CUDA. Design and scripting time was not tracked.
