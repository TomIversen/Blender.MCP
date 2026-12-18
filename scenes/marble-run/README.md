# Marble Run

A striped marble rolls down a brass-edged spiral, topples 13 colourful dominoes, and triggers a suspended brass bell. The seven-second animation has synchronized rail taps, domino impacts, and a bell tone.

<img src="marble-run.png" alt="A teal spiral marble track, a row of dominoes, and a brass bell on a wooden base" width="320">

[Blender project](marble-run.blend) · [Still render](marble-run.png) · [Animation with sound](marble-run.mp4)

The scene was built via MCP. The [build script](../../scripts/marble-run/build_scene.py) creates the model and keyframes, and the [audio script](../../scripts/marble-run/synthesize_audio.py) generates the sound track that is packed into the Blender file. See the [script guide](../../scripts/README.md#marble-run) for build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file with sound | About 1.5 s |
| Render the still at 1200 × 900 | About 12 s |
| Render the 168-frame MP4 at 600 × 450 with audio | About 2 min 27 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The video was rendered in Cycles with CUDA. Design, scripting, and iteration time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 marble-run
```

Blender saves `scenes/marble-run/marble-run-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/marble-run/marble-run-generated.mp4`.

```powershell
.\render.ps1 marble-run -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Miniature` profile for soft highlights and richer colours. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 marble-run -Source Generated -Profile Miniature
```

The result is `renders/marble-run/marble-run-generated-miniature.mp4`. To grade an existing `scenes/marble-run/marble-run.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
