# The Impossible Machine

[Film](the-impossible-machine.mp4) · [Still](the-impossible-machine.png) · [Blender project](the-impossible-machine.blend) · [Brief](brief.md) · [Scripts](../../scripts/the-impossible-machine/)

<img src="the-impossible-machine.png" alt="A teal coffee pot tips behind a brass gear, pouring into a striped porcelain cup on rails" width="320">

A teaspoon releases a red marble. After two turns around a wooden spiral, the marble topples seven pieces of sugar. The last one tips a balance and releases a weight that draws a cup beneath the spout. A second weight rights the pot as a sliding gate drops the marble into a saucer.

The silent film is one continuous 45-second shot at 24 fps. The Blender file opens at frame 841, 35 seconds into the shot. Timeline markers identify the handoffs.

| Frames | Action |
| --- | --- |
| 1–204 | The spoon tips and the marble follows the spiral. |
| 205–332 | The sixth block lies flat on the runway. The seventh lands on the raised brass pan. The beam tips and the shelf swings clear. |
| 333–624 | A weighted pulley draws the carriage along the rails. |
| 625–912 | The cup trips the latch. The geared pot tilts and the coffee rises. |
| 913–1080 | The second weight descends, the stream drains and the marble lands. |

The [motion script](../../scripts/the-impossible-machine/motion.py) defines the timing, camera moves and positions. The [builder](../../scripts/the-impossible-machine/build_scene.py) keys the mechanisms and liquid. The stream is a tapered curve, with a separate fill surface and animated rings. The model uses keyframes for timing and contact. It does not simulate rigid bodies or fluid dynamics.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image). Use Blender 5.2.6 LTS from the repository root. Move previous generated files aside before rebuilding.

```powershell
.\build.ps1 the-impossible-machine
```

The builder saves `scenes/the-impossible-machine/the-impossible-machine-generated.blend` with Cycles GPU Compute enabled.

## Render the source

Render the generated project and verify the PNG and MP4 beside it. Both output names use the same `the-impossible-machine-generated` stem. Add `-Format Still` or `-Format Video` to render one output.

```powershell
.\render.ps1 the-impossible-machine
.\verify.ps1 the-impossible-machine
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/the-impossible-machine/the-impossible-machine-generated.blend -P scripts/the-impossible-machine/inspect.py
```

The [scene check](../../scripts/the-impossible-machine/inspect.py) reads all 1,080 frames. It compares the nominal contact points and gear angles, checks that the stream reaches the rising surface and tests the ripples against the inside of the cup. It also checks the marble framing at release and landing. The verifier checks the gap between the pan and beam and the support under the last two blocks. On frames 300–374 it tests the shelf and arm meshes for intersections with the bolt, bearing, pin, beam and pan.

Build and save took 0.99 s inside Blender 5.2.6 LTS. Cycles on the GPU rendered the 2560 × 1440 PNG in 10.49 s and the 1280 × 720 H.264 film in 15 min 16 s, including Docker startup. Design and scripting time were untracked.

FFprobe counted 1,080 frames at 24 fps. I reviewed 24 frames across the film. Frame 841 matched the composition of the downscaled still (SSIM 0.977).

## Post-processing

To grade the published MP4 without rebuilding, run the first command. It creates `renders/the-impossible-machine/the-impossible-machine-cinematic.mp4`. The second command exports a half-size still from the published PNG.

```powershell
.\postprocess.ps1 the-impossible-machine -Source Published -Profile Cinematic
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/the-impossible-machine/the-impossible-machine.png -vf scale=1280:720 -vframes 1 renders/the-impossible-machine/small.png
```
