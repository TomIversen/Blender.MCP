# A Weather Station Above the Clouds

Cup anemometers turn beside a small summit shelter. The first warm light reaches the ridge as a drifting cloud bank uncovers a neighboring peak.

<img src="weather-station-above-the-clouds.png" alt="An instrument mast and weather station on a rocky sunrise ridge above a bank of clouds" width="320">

[Blender project](weather-station-above-the-clouds.blend) · [Still render](weather-station-above-the-clouds.png) · [Animation](weather-station-above-the-clouds.mp4)

The [build script](../../scripts/weather-station-above-the-clouds/build_scene.py) generates the scene. It covers the station and instruments, two rocky ridges, and the animated clouds and sunrise. The [script guide](../../scripts/README.md#coastal-workshop-and-still-life-scenes) includes the build, render, and verification commands.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | 6.5 s |
| Render the still at 1200 × 900 | 7.6 s |
| Render the 96-frame MP4 at 600 × 450 | 168.7 s |

Times were measured in Blender 5.2.3. Build time includes startup and save. Cycles used CUDA for rendering. The animation runs for 4 seconds at 24 fps. Design and scripting time was untracked.
