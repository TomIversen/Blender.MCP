# Parametric City

A miniature city on a brass-trimmed plinth, with glass towers, terracotta buildings, marked streets, traffic, and parks with trees and fountains. The default layout has 25 blocks, including seven parks.

<img src="parametric-city.png" alt="An architectural city model with miniature high-rises, marked roads, and green parks" width="320">

[Blender project](parametric-city.blend) · [Still render](parametric-city.png)

Select **Parametric City** in Blender and open **Modifiers → City controls**.

| Control | Effect |
| --- | --- |
| **Blocks per side** | Sets the grid from 2 × 2 to 8 × 8. The camera adjusts its framing. |
| **Building height** | Scales the buildings vertically from 0.45× to 1.8×. |
| **Green space** | Sets the percentage of blocks used as parks, rounded to the nearest whole block. |

The scene was built via MCP. The [build script](../../scripts/parametric-city/build_scene.py) generates the reusable modules and Geometry Nodes network. The [verification script](../../scripts/parametric-city/verify_scene.py) exercises all three controls. See the [script guide](../../scripts/README.md#parametric-city) to rebuild it.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 0.7 s |
| Render the still at 1200 × 1050 | About 12 s |

The build measurement includes startup and save in Blender 5.2.3. Design, scripting, and iteration time was not tracked.
