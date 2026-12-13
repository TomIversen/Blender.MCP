# A Greenhouse After the Rain

A water drop hangs from the tip of a bent seedling leaf and refracts nearby greenhouse glazing. A shallow focus keeps the drop and leaf edge distinct from the misty greenhouse behind.

<img src="greenhouse-after-the-rain.png" alt="A rain drop hanging from a green seedling above a terracotta pot" width="320">

[Blender project](greenhouse-after-the-rain.blend) · [Still render](greenhouse-after-the-rain.png)

The [build script](../../scripts/greenhouse-after-the-rain/build_scene.py) generates the scene. It covers the modeled leaves and veins, damp potting soil, greenhouse, and refractive drop. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.4 s |
| Render the still at 1200 × 900 | 6.6 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. Design and scripting time was untracked.
