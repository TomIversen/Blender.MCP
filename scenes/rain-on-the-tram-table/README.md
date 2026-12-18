# Rain on the Tram Table

A tram ticket and wet umbrella sit under the window. Clear raindrops refract the passing streetcar's lights as warm reflections move across the varnished tabletop.

<img src="rain-on-the-tram-table.png" alt="A tram ticket and burgundy umbrella on a table beneath a rainy window" width="320">

[Blender project](rain-on-the-tram-table.blend) · [Still render](rain-on-the-tram-table.png) · [Animation](rain-on-the-tram-table.mp4)

The [build script](../../scripts/rain-on-the-tram-table/build_scene.py) generates the interior, rain animation, and streetcar rig. The [rainwater material](../../scripts/rain-on-the-tram-table/rain_material.py) uses Glass BSDF with an index of refraction of 1.333 for the beads, drops, and wet trails. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 0.9 s |
| Render the still at 1200 × 900 | 5.6 s |
| Render the 96-frame MP4 at 600 × 450 | 82.8 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. The animation runs for 4 seconds at 24 fps. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 rain-on-the-tram-table
```

Blender saves `scenes/rain-on-the-tram-table/rain-on-the-tram-table-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/rain-on-the-tram-table/rain-on-the-tram-table-generated.mp4`.

```powershell
.\render.ps1 rain-on-the-tram-table -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Cinematic` profile for extra contrast and a light vignette. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 rain-on-the-tram-table -Source Generated -Profile Cinematic
```

The result is `renders/rain-on-the-tram-table/rain-on-the-tram-table-generated-cinematic.mp4`. To grade an existing `scenes/rain-on-the-tram-table/rain-on-the-tram-table.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
