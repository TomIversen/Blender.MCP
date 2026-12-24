# The Last Train Through the Mountains

A steam train emerges from a mountain tunnel, crosses a granite viaduct beside a waterfall and passes Skardli station at dusk. The last lit window disappears behind a rock spur.

[Scene brief](brief.md) · [Seven shots](development.md#phase-85--seven-shots) · [Development log](development.md) · [Scripts](../../scripts/last-train-through-the-mountains/)

## Final files

Phase 8.7 is rendered and verified, pending creative approval. These links open the local outputs. Git excludes generated projects, generated stills, videos and the `renders/` directory. On a fresh checkout, use the build and render instructions below.

| Local file | Details |
| --- | --- |
| [Full HD film](last-train-through-the-mountains-generated.mp4) | Silent H.264, 1920 × 1080, 45 s, 1,080 frames at 24 fps, 441 MB |
| [4K still](last-train-through-the-mountains-generated.png) | 3840 × 2160, frame 577 at 24 s |
| [Editable Blender project](last-train-through-the-mountains-generated.blend) | Blender 5.2.6 LTS, 590 m of track and seven cameras |

The project opens on the bridge. To watch the complete edit, start at frame 1 in camera view. The train and cameras use native Blender animation. No external simulation cache is required.

## Build with Docker

Follow the [WSL2 and Docker setup](../../docker/README.md#headless-blender-in-wsl2) for Blender 5.2.6 LTS. Run all commands from the repository root. Before a fresh build, archive any previous `-generated` outputs and the corresponding `renders/last-train-through-the-mountains/phase-8.7/` directory together.

```powershell
.\build.ps1 last-train-through-the-mountains
```

The [builder](../../scripts/last-train-through-the-mountains/build_scene.py) creates `scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.blend`.

## Render the source

Use the [delivery runner](../../scripts/last-train-through-the-mountains/deliver.ps1) for the final render. The shared video preset forces denoising and eight samples. The [delivery renderer](../../scripts/last-train-through-the-mountains/render_delivery.py) retains the project settings and only halves the resolution for video.

```powershell
$scene = 'last-train-through-the-mountains'
$file = "scenes/$scene/$scene-generated.blend"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender $file --python "scripts/$scene/verify_motion.py"
.\scripts\last-train-through-the-mountains\deliver.ps1
```

The runner reads the saved generated project and writes its matching `-generated.png` (3840 × 2160) and `-generated.mp4` (1920 × 1080, 24 fps). The intermediate sequence is `renders/last-train-through-the-mountains/phase-8.7/frames/train-0001.png` through `train-1080.png`. The delivery run reused the separately timed bridge frame.

For an interrupted render, leave the project unchanged and rerun the delivery command. A project digest prevents mixing different builds. The renderer checks PNG dimensions and the end marker before skipping existing frames. Move an incomplete image or partial movie aside before retrying. `renders/last-train-through-the-mountains/phase-8.7/times.txt` records the completed ranges. Use a fresh output directory for a revised build.

The Docker FFmpeg service encodes H.264 at CRF 16. After FFprobe checks the stream, the runner calls the shared scene verifier and [delivery comparison](../../scripts/last-train-through-the-mountains/verify_delivery.py). The comparison uses 22 decoded frames, including both sides of each cut and the 4K still downscaled to match frame 577. To repeat the checks on an existing generated export, run the delivery command with `-VerifyOnly`.

## Post-processing

To grade the existing full film without rebuilding, select the generated source. The input is `scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.mp4` and the export is `renders/last-train-through-the-mountains/last-train-through-the-mountains-generated-cinematic.mp4`. Omitting `-Source Generated` selects the earlier five-second study.

```powershell
.\postprocess.ps1 last-train-through-the-mountains -Source Generated -Profile Cinematic
```

To make a 1080p copy of the 4K still, use the [Docker FFmpeg service](../../docker/README.md#png-sequences-and-post-processing). The command leaves the source intact and refuses to replace an existing export.

```powershell
New-Item -ItemType Directory -Force renders/last-train-through-the-mountains
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.png -vf scale=1920:1080:flags=lanczos -update 1 renders/last-train-through-the-mountains/crossing-1080p.png
```

## Verification and timing

Cycles ran on a Quadro RTX 4000 using CUDA with a fixed sampling seed and up to 64 samples. Both outputs have denoising disabled. Grain is visible in the fog and shadows. The [preview filter test](development.md#phase-87--delivery-render) was excluded from delivery.

| Pass | Measured time |
| --- | ---: |
| Docker build | 12.98 s |
| 4K still | 743.30 s |
| Full HD sequence including frame 577 once | 32 h 52 min 25 s |
| Main run including the still, encoding and verification | 33 h 04 min 02 s |

The main run reused frame 577, rendered separately in 180.14 s. The last two rows overlap. Design and scripting time was not tracked. See [earlier measurements](development.md#measured-times).

The motion checks passed across all 1,080 frames. FFprobe confirmed the stream format, duration and frame count. The delivery checks compared 22 decoded frames to the renders. The downscaled 4K still and decoded frame 577 differed by a mean absolute 8.47 RGB levels on a 0–255 scale.

## Earlier study

<img src="last-train-through-the-mountains.png" alt="Phase 7 study of the steam locomotive crossing the autumn gorge beside the waterfall" width="320">

The [tracked project](last-train-through-the-mountains.blend) and [still](last-train-through-the-mountains.png) preserve phase 7. Its [local five-second study](last-train-through-the-mountains.mp4) starts on the bridge at frame 1 and cuts to the running gear at frame 37. See the [study commands](development.md#five-second-study).
