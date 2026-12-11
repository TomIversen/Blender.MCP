# Cabin in a Snow Globe

A warmly lit timber cabin sits among snow-covered spruce trees inside a glass globe on a brass-trimmed base. Falling snow and a full camera orbit form an eight-second loop at 24 fps.

<img src="snow-globe-cabin.png" alt="An illuminated cabin and snow-covered spruce trees inside a glass snow globe" width="640">

[Blender project](snow-globe-cabin.blend) · [Still render](snow-globe-cabin.png) · [Animation](snow-globe-cabin.mp4)

The scene was built via MCP. The [build script](../../scripts/snow-globe/build_scene.py) creates the models, materials, lighting, and camera, then runs the [animation script](../../scripts/snow-globe/animate_scene.py). See the [script guide](../../scripts/README.md#cabin-in-a-snow-globe) to rebuild or render it.

| Step | Measured time |
| --- | --- |
| Build and save the animated Blender file | 1.9–2.0 s |
| Render the still at 1000 × 1120 | About 18 s |
| Render the 192-frame MP4 at 600 × 672 | About 5 min 30 s |

The build range is from two runs of Blender 5.2.3 in background mode, including startup and save. The video was rendered in Cycles with CUDA. Design, scripting, and iteration time was not tracked.
