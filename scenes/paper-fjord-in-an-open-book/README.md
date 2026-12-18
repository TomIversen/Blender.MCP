# A Paper Fjord in an Open Book

A pop-up atlas opens to reveal a paper fjord, folded cliffs, cutout spruces, and a tiny ferry that rises on a tab.

<img src="paper-fjord-in-an-open-book.png" alt="A green clothbound book opens to reveal folded paper cliffs and a red ferry" width="320">

[Blender project](paper-fjord-in-an-open-book.blend) · [Still render](paper-fjord-in-an-open-book.png) · [Animation](paper-fjord-in-an-open-book.mp4)

The [build script](../../scripts/paper-fjord-in-an-open-book/build_scene.py) generates the scene. It covers the hinged covers, card-stock folds, cutout trees, and keyed ferry tab. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 1.8 s |
| Render the still at 1200 × 900 | 8.5 s |
| Render the 96-frame MP4 at 600 × 450 | 137.9 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. The animation runs for 4 seconds at 24 fps. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 paper-fjord-in-an-open-book
```

Blender saves `scenes/paper-fjord-in-an-open-book/paper-fjord-in-an-open-book-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/paper-fjord-in-an-open-book/paper-fjord-in-an-open-book-generated.mp4`.

```powershell
.\render.ps1 paper-fjord-in-an-open-book -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Miniature` profile for soft highlights and richer colours. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 paper-fjord-in-an-open-book -Source Generated -Profile Miniature
```

The result is `renders/paper-fjord-in-an-open-book/paper-fjord-in-an-open-book-generated-miniature.mp4`. To grade an existing `scenes/paper-fjord-in-an-open-book/paper-fjord-in-an-open-book.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
