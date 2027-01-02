# A Year in Thirty Seconds

[Film](a-year-in-thirty-seconds.mp4) · [Still](a-year-in-thirty-seconds.png) · [Blender project](a-year-in-thirty-seconds.blend) · [Brief](brief.md) · [Scripts](../../scripts/a-year-in-thirty-seconds/)

<img src="a-year-in-thirty-seconds.png" alt="Golden leaves drift from a forked maple toward a pale boulder in a blue mountain lake at sunset" width="320">

A locked camera watches a crooked maple through one year. The tree, pale boulder and distant hills stay in place while the light and reflections shift. The silent film runs for 30 seconds at 24 fps. The project opens on frame 457, 19 seconds into the shot.

| Frames | Season | Motion |
| --- | --- | --- |
| 1–168 | Spring | The ice recedes, blossoms open and petals drift down. |
| 169–360 | Summer | Leaves fill the crown as clouds pass and the breeze breaks up the reflection. |
| 361–552 | Autumn | Patches of gold spread through the tree. Leaves drift toward the boulder and the sun sets behind the ridge. |
| 553–720 | Winter | Frost spreads from the bank, snow collects on the forks and the wind subsides. |

The [builder](../../scripts/a-year-in-thirty-seconds/build_scene.py) creates the landscape, animated materials and snow strips from the upper faces of the branches. The [motion script](../../scripts/a-year-in-thirty-seconds/motion.py) animates blade shape keys and falling leaves. Cycles traces the reflection on the lake. Animated noise controls the ripples and ice edge.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) for Blender 5.2.6 LTS. Run these commands from the repository root with previous generated outputs moved aside.

```powershell
.\build.ps1 a-year-in-thirty-seconds
```

The builder saves `scenes/a-year-in-thirty-seconds/a-year-in-thirty-seconds-generated.blend` with GPU Compute enabled.

## Render the source

The renderer reads the generated project and writes `a-year-in-thirty-seconds-generated.png` and `a-year-in-thirty-seconds-generated.mp4` beside it. Use `-Format Still` or `-Format Video` for a single output.

```powershell
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T blender scenes/a-year-in-thirty-seconds/a-year-in-thirty-seconds-generated.blend -P scripts/a-year-in-thirty-seconds/inspect.py
.\render.ps1 a-year-in-thirty-seconds
.\verify.ps1 a-year-in-thirty-seconds
```

The [scene check](../../scripts/a-year-in-thirty-seconds/inspect.py) checks the camera and landmarks throughout the shot, measures frame-to-frame changes in 24 foliage patches and checks where snow meets bark. For seven small previews in `renders/a-year-in-thirty-seconds/`, run the following command.

```powershell
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T -v ./renders:/workspace/renders gpu scenes/a-year-in-thirty-seconds/a-year-in-thirty-seconds-generated.blend -P scripts/a-year-in-thirty-seconds/preview.py
```

Building and saving took 4.29 s inside Blender 5.2.6 LTS. The Cycles CUDA render took 13.84 s for the 2560 × 1440 PNG and 10 min 9 s for the 1280 × 720 H.264 film, including Docker startup. Design and scripting time were untracked.

FFprobe counted 720 frames at 24 fps. A review of 20 frames covered thaw, flowering, summer winds, leaf fall and the freeze. The composition of frame 457 matched the scaled still (SSIM 0.974).

## Post-processing

To process the published film without rebuilding, use the first command. It exports `renders/a-year-in-thirty-seconds/a-year-in-thirty-seconds-cinematic.mp4`. The second command makes a 1280 × 720 copy of the published still in the same folder.

```powershell
.\postprocess.ps1 a-year-in-thirty-seconds -Source Published -Profile Cinematic
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/a-year-in-thirty-seconds/a-year-in-thirty-seconds.png -vf scale=1280:720 -frames:v 1 renders/a-year-in-thirty-seconds/small.png
```
