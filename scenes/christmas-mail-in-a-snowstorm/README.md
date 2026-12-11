# Christmas Mail in a Snowstorm

A gnome on wooden skis stops at a red mailbox to deliver a wax-sealed letter. An amber lantern catches the sideways snow while the ski tracks fill in. In the 5.5-second animation, a gust lifts the envelope, the gnome catches it, and the letter goes into the slot.

<img src="christmas-mail-in-a-snowstorm.png" alt="A gnome on skis holds an envelope near a red mailbox and a glowing lantern in a snowstorm" width="320">

[Blender project](christmas-mail-in-a-snowstorm.blend) · [Still render](christmas-mail-in-a-snowstorm.png) · [Animation](christmas-mail-in-a-snowstorm.mp4)

The [build script](../../scripts/christmas-mail-in-a-snowstorm/build_scene.py) creates the diorama, letter and reaching motion, and the shape key that fills the ski grooves. See the [script guide](../../scripts/README.md#christmas-mail-in-a-snowstorm) for build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 2.4 s |
| Render the still at 1200 × 900 | About 13 s |
| Render the 132-frame MP4 at 600 × 450 | About 1 min 52 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation was rendered in Cycles with CUDA. Design and scripting time was not tracked.
