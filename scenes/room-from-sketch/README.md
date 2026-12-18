# Room from a Sketch

A 5.20 × 4.00 m cutaway reading room with a cinnamon sofa, woven rug, oak writing desk, and a bookcase. The Blender project includes three cameras for the cutaway, an interior view, and a closer view of the desk.

<img src="reading-room-cutaway.png" alt="A furnished cutaway reading room with a wide window, sofa, oak desk, and bookcase" width="320">

[Floor-plan sketch](floor-plan.svg) · [Blender project](reading-room.blend) · [Cutaway render](reading-room-cutaway.png) · [Interior render](reading-room-interior.png)

The floor plan and Blender model share the same [layout file](../../scripts/room-from-sketch/layout.json), which defines the room dimensions, openings, and furniture anchors. The original sketch was generated from that layout, and the [build script](../../scripts/room-from-sketch/build_scene.py) built the furnished room via MCP. See the [script guide](../../scripts/README.md#room-from-a-sketch) for reproduction steps.

| Step | Measured time |
| --- | --- |
| Draw the SVG floor plan | Under 1 s |
| Build and save the Blender file | About 0.9 s |
| Render the cutaway at 1200 × 1040 | About 44 s |
| Render the interior at 1200 × 840 | About 58 s |

The build includes startup and save in Blender 5.2.3. Both views were rendered in Cycles on the CPU. Design, scripting, and iteration time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 room-from-sketch
```

Blender saves `scenes/room-from-sketch/reading-room-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/room-from-sketch/reading-room-generated.png`.

```powershell
.\render.ps1 room-from-sketch -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/room-from-sketch/reading-room-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/reading-room-graded.png
```

The result is `renders/reading-room-graded.png`. To skip building and rendering, use `scenes/room-from-sketch/reading-room-cutaway.png` as the input after `-i`.
