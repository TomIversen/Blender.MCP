# The Barn Gnome and the Bowl of Porridge

A barn gnome in a large red wool hat sits at a warmly lit doorway with a steaming bowl of porridge. Paw prints lead across the blue evening snow to the steps. In the six-second animation, a ginger cat creeps up all three steps while the gnome looks into the barn.

<img src="barn-gnome-and-porridge.png" alt="A ginger cat approaches a gnome holding a steaming bowl of porridge in a snowy, warmly lit barn doorway" width="320">

[Blender project](barn-gnome-and-porridge.blend) · [Still render](barn-gnome-and-porridge.png) · [Animation](barn-gnome-and-porridge.mp4)

The [build script](../../scripts/barn-gnome-and-porridge/build_scene.py) creates the barn, sculpted paw prints, characters, and keyframed climb and glance. See the [script guide](../../scripts/README.md#the-barn-gnome-and-the-bowl-of-porridge) for build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 1.7 s |
| Render the still at 1200 × 900 | About 20 s |
| Render the 144-frame MP4 at 600 × 450 | About 2 min 19 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation was rendered in Cycles with CUDA. Design and scripting time was not tracked.
