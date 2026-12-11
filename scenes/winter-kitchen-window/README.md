# A Winter Morning Through the Kitchen Window

A steaming cup of coffee sits on a warm oak sill. Frost clings to the glass, and a neighbor lifts a shovel beneath a streetlamp as the sky starts to brighten.

<img src="winter-kitchen-window.png" alt="A steaming coffee cup on a frosted kitchen window sill with a neighbor shoveling snow outside" width="320">

[Blender project](winter-kitchen-window.blend) · [Coffee in focus](winter-kitchen-window.png) · [Garden in focus](winter-kitchen-window-garden.png)

The camera starts focused on the coffee and shifts focus to the neighbor by frame 48. The [build script](../../scripts/winter-kitchen-window/build_scene.py) creates the scene and the focus keyframes. The [render script](../../scripts/winter-kitchen-window/render_scene.py) exports both views.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 2 s |
| Render both stills at 1200 × 900 | About 30 s total |

Times were measured in Blender 5.2.3. The build includes startup and save. Design and scripting time was not tracked.
