# Polar Night at the Quay

A single work lamp aboard a moored fishing boat lights a snowy quay. The boat rocks as ripples break up its reflection.

<img src="polar-night-at-the-quay.png" alt="A blue fishing boat with a warm work light beside a snowy quay" width="320">

[Blender project](polar-night-at-the-quay.blend) · [Still render](polar-night-at-the-quay.png) · [Animation](polar-night-at-the-quay.mp4)

The [build script](../../scripts/polar-night-at-the-quay/build_scene.py) generates this scene. It covers the hull and quay, the rocking boat, the moving water shader, and drifting snow. The [script guide](../../scripts/README.md#final-seven-winter-scenes) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 3.0 s |
| Render the still at 1200 × 900 | 13.6 s |
| Render the 96-frame MP4 at 600 × 450 | 78.0 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The animation runs for 4 seconds and was rendered in Cycles with CUDA. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 polar-night-at-the-quay
```

Blender saves `scenes/polar-night-at-the-quay/polar-night-at-the-quay-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/polar-night-at-the-quay/polar-night-at-the-quay-generated.mp4`.

```powershell
.\render.ps1 polar-night-at-the-quay -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Winter` profile for cool shadows and warm highlights. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 polar-night-at-the-quay -Source Generated -Profile Winter
```

The result is `renders/polar-night-at-the-quay/polar-night-at-the-quay-generated-winter.mp4`. To grade an existing `scenes/polar-night-at-the-quay/polar-night-at-the-quay.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
