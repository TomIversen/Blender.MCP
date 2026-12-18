# The Rainforest Suspension Bridge

<img src="rainforest-suspension-bridge.png" alt="A timber suspension bridge curves across a misty rainforest gorge, with a waterfall behind it and two toucans at the far landing" width="320">

A tree frog perches on a broad leaf after a shower. The camera slips past a timber post and follows an orange leaf over the edge of the bridge. As the gorge opens up, look for two toucans on the far bank. One takes flight in the last three seconds.

[Blender project](rainforest-suspension-bridge.blend) · [Still](rainforest-suspension-bridge.png) · [Local film](rainforest-suspension-bridge.mp4) · [Brief](brief.md) · [Scripts](../../scripts/rainforest-suspension-bridge/) · [Build instructions](../../scripts/README.md#the-rainforest-suspension-bridge)

Frame 289 is the still composition. Scrub from frame 1 for the frog, 145 for the falling leaf and 365 for the takeoff. The 42 m crossing uses a lattice for lateral sway. The foliage is grouped by material, with separate collections for the frog, leaf and birds. Animated shader textures create moving mist and falling water. The film is silent. MP4 files are ignored by Git and can be regenerated locally.

## Production

Blender 5.2.5 LTS, Cycles CUDA on a Quadro RTX 4000 with OptiX denoising. Both outputs are 1920 × 1080. The H.264 film runs for 18 seconds at 24 fps (432 frames).

| Step | Elapsed time |
| --- | ---: |
| Build and save | 6.06 s |
| PNG at frame 289 | 7.76 s |
| MP4 | 45 min 21.77 s |

Measured times include Blender startup for each command. Design and scripting time was not tracked.
