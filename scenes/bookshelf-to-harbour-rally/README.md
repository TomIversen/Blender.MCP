# The Bookshelf to Harbour Rally

Six miniature cars leave a bookshelf and split between a timber viaduct and a tunnel road. They meet again on the way to Vestvik. At the quay, yellow 12 beats green 24 to the bell by three frames.

<img src="bookshelf-to-harbour-rally.png" alt="Green 24, red 7 and yellow 12 round the lighthouse bend above blue water as the other three cars leave the bridge" width="320">

[Editable Blender project](bookshelf-to-harbour-rally.blend) · [4K still](bookshelf-to-harbour-rally.png) · [Silent film](bookshelf-to-harbour-rally.mp4) · [Original brief](BRIEF.md) · [Build scripts](../../scripts/bookshelf-to-harbour-rally/) · [Commands](../../scripts/README.md#the-bookshelf-to-harbour-rally)

The project opens at frame 1,501. Play from frame 1 to see the full race. The 13 camera markers switch views automatically. Each car has a separate collection with editable body, steering and wheel animation.

| Step | Measured time |
| --- | --- |
| Build and save | 21.0 s |
| Render 3840 × 2160 PNG | 63.4 s |
| Render 1920 × 1080 MP4, 2,160 frames at 60 fps | 1 h 50 min 40 s |

Times include Docker and Blender startup. Blender 5.2.6 LTS ran under WSL2 with Cycles CUDA on a Quadro RTX 4000. Design and scripting time was untracked.

The [race check](../../scripts/bookshelf-to-harbour-rally/check_race.py) confirmed the finish order of 12, 24, 7, 31, 3 and 55. It checks body envelopes and wheel travel, without testing every mesh for intersections. The still matches the 25-second shot in the film.

The course uses a common station scale of about 18.8 m to the finish. The lighthouse stands outside the bend so it appears behind the pack. A low tracking camera looks back at the cars, with green on the left and yellow on the right. The barriers, suspension and bell use timed keyframes. The opening holds on the bell before cutting to the shelf. The paddle and bell move together without a physical linkage simulation.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 bookshelf-to-harbour-rally
```

Blender saves `scenes/bookshelf-to-harbour-rally/bookshelf-to-harbour-rally-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/bookshelf-to-harbour-rally/bookshelf-to-harbour-rally-generated.mp4`.

```powershell
.\render.ps1 bookshelf-to-harbour-rally -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `HomeMovie` profile for faded colour and subtle camera weave. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 bookshelf-to-harbour-rally -Source Generated -Profile HomeMovie
```

The result is `renders/bookshelf-to-harbour-rally/bookshelf-to-harbour-rally-generated-homemovie.mp4`. To grade an existing `scenes/bookshelf-to-harbour-rally/bookshelf-to-harbour-rally.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
