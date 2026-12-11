# The Christmas Tree on the Frozen Lake

The camera glides from a red ornament on the shore to a lone decorated spruce, with colored lights reflected on the ice.

<img src="christmas-tree-frozen-lake.png" alt="A lit Christmas tree and its reflection on a dark frozen lake" width="320">

[Blender project](christmas-tree-frozen-lake.blend) · [Still render](christmas-tree-frozen-lake.png) · [Animation](christmas-tree-frozen-lake.mp4)

The [build script](../../scripts/christmas-tree-frozen-lake/build_scene.py) generates this scene. It covers the shore ornament, layered spruce, lights and reflections, frozen lake, and animated camera glide. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 2.6 s |
| Render the still at 1200 × 900 | 12.2 s |
| Render the 96-frame MP4 at 600 × 450 | 170.1 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation runs for 4 seconds and was rendered in Cycles with CUDA. Design and scripting time was untracked.
