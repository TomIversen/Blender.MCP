# Kelp Forest at Low Tide

A low camera looks up through olive and gold kelp fronds toward a rippled water surface. In the five-second loop, blades sway at two different rates, bands of light drift across the sand, and a small silver fish swims past once.

<img src="kelp-forest-at-low-tide.png" alt="A silver fish passes between tall kelp fronds over sunlit sand" width="320">

[Blender project](kelp-forest-at-low-tide.blend) · [Still render](kelp-forest-at-low-tide.png) · [Animation](kelp-forest-at-low-tide.mp4)

The [build script](../../scripts/kelp-forest-at-low-tide/build_scene.py) creates the editable kelp meshes and their shape keys, the animated caustic pattern, and the fish's swim path. The [script guide](../../scripts/README.md#kelp-forest-at-low-tide) includes build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 2.5 s |
| Render the still at 1200 × 900 | 12.2 s |
| Render the 120-frame MP4 at 600 × 450 | 155.6 s |

Times were measured in Blender 5.2.3. The build includes startup and save. Cycles used CUDA for rendering. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 kelp-forest-at-low-tide
```

Blender saves `scenes/kelp-forest-at-low-tide/kelp-forest-at-low-tide-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/kelp-forest-at-low-tide/kelp-forest-at-low-tide-generated.mp4`.

```powershell
.\render.ps1 kelp-forest-at-low-tide -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Cinematic` profile for extra contrast and a light vignette. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 kelp-forest-at-low-tide -Source Generated -Profile Cinematic
```

The result is `renders/kelp-forest-at-low-tide/kelp-forest-at-low-tide-generated-cinematic.mp4`. To grade an existing `scenes/kelp-forest-at-low-tide/kelp-forest-at-low-tide.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
