# Animated New Year Card

[Local film](animated-new-year-card.mp4) · [Blender project](animated-new-year-card.blend) · [4K still](animated-new-year-card.png) · [Brief](BRIEF.md) · [Builder](../../scripts/animated-new-year-card/build_scene.py) · [Checks](../../scripts/animated-new-year-card/inspect.py)

<img src="animated-new-year-card.png" alt="Blue, green, gold and coral fireworks over a pop-up harbor with Happy New Year 2027 in gold" width="320">

The clock in the cover matches the dial on the harbor tower. The straight tower and its fixed copper spire fold up with the boathouses in front of both mountain ridges. A child points to the fireworks while a ferry crosses the foil fjord. The cover and ridges pivot on hinges. The ferry and pier use animated scale to unfold.

The project opens at frame 601. Select the text object `Greeting` to edit the inscription. Its serif font is packed into the project. Scrub the 720-frame timeline at 24 fps to inspect the animation. The silent Full HD film runs for 30 seconds. MP4 files are local and excluded from Git.

| Frame | View |
| --- | --- |
| 1 / 72 | Clock detail and closed cover |
| 133 / 161 / 193 | Opening folds, tower and spire rising together, fully raised harbor |
| 241 / 287 / 300 | Midnight, first red burst and last frame with the arm down |
| 311 / 321 / 414 | Arm lifting, boy pointing and violet spiral |
| 601 / 664 | Full greeting and final silver star |

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) for Blender 5.2.6 LTS. From the repository root, create `scenes/animated-new-year-card/animated-new-year-card-generated.blend` with the following command.

```powershell
.\build.ps1 animated-new-year-card
```

The [MCP commands](../../scripts/README.md#animated-new-year-card) also support a fresh build with readback and eight camera previews and three side views.

## Render the source

Render the saved project to `scenes/animated-new-year-card/animated-new-year-card-generated.png` (frame 601) and `scenes/animated-new-year-card/animated-new-year-card-generated.mp4`. The [film check](../../scripts/animated-new-year-card/check_film.py) compares the still with the same frame in the MP4 and writes two contact sheets to `renders/animated-new-year-card/`.

```powershell
.\render.ps1 animated-new-year-card -Format Still
.\render.ps1 animated-new-year-card -Format Video
.\verify.ps1 animated-new-year-card
Get-Content -Raw scripts/animated-new-year-card/check_film.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/animated-new-year-card/animated-new-year-card-generated
```

The MCP build and first readback took 11.57 s. A separate check of the saved project took 7.72 s. Cycles CUDA rendered the 3840 × 2160 still in 33.32 s and the 1920 × 1080 film in 35 min 38 s, including Docker startup. Design and scripting time were not tracked.

## Post-processing

Grade the existing `scenes/animated-new-year-card/animated-new-year-card.mp4` without opening Blender. The export goes to `renders/animated-new-year-card/animated-new-year-card-cinematic.mp4`.

```powershell
.\postprocess.ps1 animated-new-year-card -Profile Cinematic
```

Export a smaller copy of the existing still without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/animated-new-year-card
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/animated-new-year-card/animated-new-year-card.png -vf 'scale=1280:720' -vframes 1 renders/animated-new-year-card/small.png
```
