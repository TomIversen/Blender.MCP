# Winter Rally on the Living Room Floor

At wheel height, the red number 7 leads by half a car length as the cars approach the wooden bridge over a foil river. On the far bank, the green number 24 slips ahead in a shoebox tunnel and brushes the checkered flag.

<img src="winter-rally.png" alt="A red rally car leads a dark green off-roader around an orange track beneath blurred Christmas lights" width="320">

[Blender project](winter-rally.blend) · [Still render](winter-rally.png) · [Animation](winter-rally.mp4)

The project opens at frame 205. Play from frame 1 for the full eight-second race. Each wheel has a contrasting spoke and a matching stripe on the tire. The [build script](../../scripts/winter-rally/build_scene.py) calculates how far each wheel travels around the bend and saves the rotations as editable keyframes. See the [script guide](../../scripts/README.md#winter-rally-on-the-living-room-floor) for rebuild and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the project | 12.4 s |
| Render the 1920 × 1080 still | 21.7 s |
| Render the 960 × 540 MP4 at 48 fps, 384 frames | 317.7 s |

Times include Blender 5.2.5 startup for each command. Cycles rendered on a Quadro RTX 4000 using CUDA. Design and scripting time was untracked.
