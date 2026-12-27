# Living New Year Card

[Blender project](living-new-year-card.blend) · [4K still](living-new-year-card.png) · [Brief](BRIEF.md) · [Builder](../../scripts/living-new-year-card/build_scene.py) · [Checks](../../scripts/living-new-year-card/inspect.py)

<img src="living-new-year-card.png" alt="Blue, green, gold and coral fireworks over a pop-up harbor with Happy New Year 2027 in gold" width="320">

The clock in the cover matches the dial on the harbor tower. The straight tower and its fixed copper spire fold up with the boathouses in front of both mountain ridges. A child points to the fireworks while a ferry crosses the foil fjord. The cover and ridges pivot on hinges. The ferry and pier use animated scale to unfold.

The project opens at frame 601. Select the text object `Greeting` to edit the inscription. Its serif font is packed into the project. Scrub the 720-frame timeline at 24 fps to inspect the animation. The film is pending review.

| Frame | View |
| --- | --- |
| 1 / 72 | Clock detail and closed cover |
| 133 / 161 / 193 | Opening folds, tower and spire rising together, fully raised harbor |
| 241 / 287 / 300 | Midnight, first red burst and last frame with the arm down |
| 311 / 321 / 414 | Arm lifting, boy pointing and violet spiral |
| 601 / 664 | Full greeting and final silver star |

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) for Blender 5.2.6 LTS. From the repository root, create `scenes/living-new-year-card/living-new-year-card-generated.blend` with the following command.

```powershell
.\build.ps1 living-new-year-card
```

The [MCP commands](../../scripts/README.md#living-new-year-card) also support a fresh build with readback and eight camera previews and three side views.

## Render the source

Render the saved project to `scenes/living-new-year-card/living-new-year-card-generated.png` (frame 601) and `scenes/living-new-year-card/living-new-year-card-generated.mp4`. The [film check](../../scripts/living-new-year-card/check_film.py) compares the still with the same frame in the MP4 and writes two contact sheets to `renders/living-new-year-card/`.

```powershell
.\render.ps1 living-new-year-card -Format Still
.\render.ps1 living-new-year-card -Format Video
.\verify.ps1 living-new-year-card
Get-Content -Raw scripts/living-new-year-card/check_film.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/living-new-year-card/living-new-year-card-generated
```

The MCP build and readback took 12.29 s. The 3840 × 2160 still took 34.26 s with Cycles CUDA, including Docker startup. Design and scripting time were not tracked.

## Post-processing

Grade the existing `scenes/living-new-year-card/living-new-year-card.mp4` without opening Blender. The export goes to `renders/living-new-year-card/living-new-year-card-cinematic.mp4`.

```powershell
.\postprocess.ps1 living-new-year-card -Profile Cinematic
```

Export a smaller copy of the existing still without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/living-new-year-card
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/living-new-year-card/living-new-year-card.png -vf 'scale=1280:720' -vframes 1 renders/living-new-year-card/small.png
```
