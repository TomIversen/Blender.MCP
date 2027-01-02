# The Hidden Submarine

[Film](the-hidden-submarine.mp4) · [Still](the-hidden-submarine.png) · [Blender project](the-hidden-submarine.blend) · [Brief](brief.md) · [Scripts](../../scripts/the-hidden-submarine/)

<img src="the-hidden-submarine.png" alt="The yellow survey submarine Finch lights a compass rose below two towers and a luminous astrolabe" width="320">

Finch follows a carved sun symbol through a kelp forest. Its twin lamps sweep along ruined arches as the fronds light up in its wake. At the trench rim the camera rises to reveal the same symbol on a submerged plaza.

The silent shot runs for 30 seconds at 24 fps (720 frames). Open the project at frame 601, exactly 25 seconds in. The timeline markers at frames 1, 193, 481 and 601 identify the four main views. Edit the hull, lamp mount and camera target independently. The [motion script](../../scripts/the-hidden-submarine/motion.py) sets the tracking path, rotor motion, shoals, drifting particles and wake timing.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image). Run from the repository root with Blender 5.2.6 LTS. Move existing generated files aside before rebuilding.

```powershell
.\build.ps1 the-hidden-submarine
```

The [builder](../../scripts/the-hidden-submarine/build_scene.py) saves `scenes/the-hidden-submarine/the-hidden-submarine-generated.blend`. The saved Cycles project uses GPU Compute. All geometry and materials are generated locally.

## Render the source

Render the saved generated project. The shared renderer writes `the-hidden-submarine-generated.png` and `the-hidden-submarine-generated.mp4` beside it. To render only one output, add `-Format Still` or `-Format Video`.

```powershell
.\render.ps1 the-hidden-submarine
.\verify.ps1 the-hidden-submarine
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/the-hidden-submarine/the-hidden-submarine-generated.blend -P scripts/the-hidden-submarine/inspect.py
```

The [shot check](../../scripts/the-hidden-submarine/inspect.py) tests the searchlights and their cones, tracks the hull centre in camera space and checks the observation dome against 830 kelp leaves at every frame. No leaf intersections were detected.

Build and save took 10.03 s in Blender 5.2.6 LTS. Cycles CUDA on a Quadro RTX 4000 rendered the 2560 × 1440 PNG in 18.28 s and the 1280 × 720 H.264 film in 21 min 25 s, including Docker startup. Design and scripting time were untracked.

FFprobe counted 720 frames at 24 fps. Twelve frames were reviewed across the film. Frame 601 matched the composition of the still, with SSIM 0.971 after downscaling the PNG to video resolution.

## Post-processing

Use the published MP4 or still without rebuilding. The first command grades the film to `renders/the-hidden-submarine/the-hidden-submarine-cinematic.mp4`. The second exports a 1280 × 720 copy of the still.

```powershell
.\postprocess.ps1 the-hidden-submarine -Source Published -Profile Cinematic
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/the-hidden-submarine/the-hidden-submarine.png -vf scale=1280:720 -vframes 1 renders/the-hidden-submarine/small.png
```
