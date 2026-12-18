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

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 barn-gnome-and-porridge
```

Blender saves `scenes/barn-gnome-and-porridge/barn-gnome-and-porridge-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/barn-gnome-and-porridge/barn-gnome-and-porridge-generated.mp4`.

```powershell
.\render.ps1 barn-gnome-and-porridge -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Miniature` profile for soft highlights and richer colours. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 barn-gnome-and-porridge -Source Generated -Profile Miniature
```

The result is `renders/barn-gnome-and-porridge/barn-gnome-and-porridge-generated-miniature.mp4`. To grade an existing `scenes/barn-gnome-and-porridge/barn-gnome-and-porridge.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
