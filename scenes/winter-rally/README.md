# Winter Rally on the Living Room Floor

The red number 7 leads through the banked turn beneath the Christmas tree. On the far side of a foil river, the green number 24 slips ahead in a shoebox tunnel and brushes the checkered flag.

<img src="winter-rally.png" alt="A red rally car leads a dark green off-roader around an orange track beneath blurred Christmas lights" width="320">

[Blender project](winter-rally.blend) · [Still render](winter-rally.png) · [Animation](winter-rally.mp4)

The project opens at frame 103. Play from frame 1 for the full eight-second race. Each car has a separate collection with animated axles and suspension. The [build script](../../scripts/winter-rally/build_scene.py) bakes the lane paths into editable keyframes. See the [script guide](../../scripts/README.md#winter-rally-on-the-living-room-floor) for rebuild and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the project | 12.2 s |
| Render the 1920 × 1080 still | 22.2 s |
| Render the 960 × 540 MP4 at 24 fps, 192 frames | 154.0 s |

Times include Blender 5.2.5 startup for each command. Cycles rendered on a Quadro RTX 4000 using CUDA. Design and scripting time was untracked.
