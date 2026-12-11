# The Gnome's Christmas Workshop Beneath the Snow

A cutaway shows a gnome painting a toy wagon at a workbench beneath a snow-covered spruce. A wooden train circles the floor as smoke drifts from a brass chimney above.

<img src="gnomes-christmas-workshop-beneath-snow.png" alt="A warm underground workshop cutaway beneath a snowy spruce, with a round door, gnome, and toy train" width="320">

[Blender project](gnomes-christmas-workshop-beneath-snow.blend) · [Still render](gnomes-christmas-workshop-beneath-snow.png) · [Animation](gnomes-christmas-workshop-beneath-snow.mp4)

The [build script](../../scripts/gnomes-christmas-workshop-beneath-snow/build_scene.py) generates this scene. It covers the cutaway, round entrance and wreath, workbench, presents, animated toy train, and chimney smoke. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.6 s |
| Render the still at 1200 × 900 | 23.4 s |
| Render the 96-frame MP4 at 600 × 450 | 189.3 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation runs for 4 seconds and was rendered in Cycles with CUDA. Design and scripting time was untracked.
