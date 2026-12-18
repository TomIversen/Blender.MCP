# Compact Home 70

[Room tour](tour.html) · [Blender project](compact-home.blend) · [Dimensioned plan](compact-home-70m2.png) · [Build commands](../../scripts/README.md#compact-home-70)

This two-bedroom concept places a 10 × 7 m home in a Thai village garden. Palms, flowering vines and woven pendant lamps frame an 8 × 3.2 m terrace. Seven timber treads lead up to the deck, which forms the final landing 1.20 m above grade. The interior area includes partitions and excludes the terrace. The pier layout, floor height and roof are illustrative. Local flood levels and structural performance have not been assessed.

<img src="compact-home-exterior.png" alt="Raised timber house among palms with seven steps to a covered terrace" width="320">
<img src="compact-home-porch.png" alt="Flowering vines on an open timber trellis behind the terrace sofa" width="320">
<img src="compact-home-stove.png" alt="Three kitchen windows flanking the extractor" width="320">
<img src="compact-home-art.png" alt="Framed landscape beside the tall green cabinet" width="320">

Open the tour locally and choose a room or use the arrow keys. In Blender, collection 24 contains 18 cameras named `Tour |` followed by a view name. Select a camera and press Ctrl + Numpad 0 to see its view.

Collections 14–18 hold the opaque terrace roof, three indoor AC units, curtains, low railing and stationary dining fan. Collections 19–23 add the raised floor, trellis, garden setting, extractor and room details. Collection 25 holds three 36 × 117 cm windows with oak sills and raised linen blinds. Facing the cooktop, two are on the left and one is on the right. They align with the sink window at 1.00 and 2.17 m above the floor. The house has ten visible windows. A framed landscape replaces the shelves next to the tall cabinet, leaving space for the door to swing. The extractor and AC units are visual models without service routes.

[Builder](../../scripts/compact-home/build_scene.py) · [Village extension](../../scripts/compact-home/village.py) · [Live MCP](../../scripts/compact-home/show_live.py) · [View selector](../../scripts/compact-home/select_view.py) · [Village checks](../../scripts/compact-home/verify_village.py)

## Measured times

Building and saving took 8.1 s. The sofa view uses a 19 mm lens 1.15 m above the deck. All views were rendered from the same saved project with the three tall cooktop windows and framed landscape. Blender 5.3.1 rendered all 23 images with Cycles on the CPU. Times include startup. Design, scripting and live MCP time were untracked.

| View | Pixels | Render |
| --- | --- | --- |
| [Raised house and garden](compact-home-exterior.png) | 1800 × 1200 | 29.4 s |
| [Furnished section](compact-home.png) | 1800 × 1440 | 28.5 s |
| [Overhead plan](compact-home-plan.png) | 1800 × 1440 | 27.7 s |
| [The garden entrance](compact-home-deck.png) | 1800 × 1200 | 33.7 s |
| [Sink and cooking area](compact-home-kitchen.png) | 1800 × 1200 | 33.1 s |
| [Dining table and ceiling fan](compact-home-dining.png) | 1800 × 1200 | 46.4 s |
| [Window seat and sofa](compact-home-lounge.png) | 1800 × 1200 | 42.6 s |
| [Overhead layout](compact-home-bath.png) | 1200 × 1200 | 35.3 s |
| [Seven steps to the terrace](compact-home-steps.png) | 960 × 640 | 7.9 s |
| [Climbing screen and seating](compact-home-porch.png) | 960 × 640 | 15.8 s |
| [View from the terrace sofa](compact-home-sofa.png) | 1800 × 1200 | 32.9 s |
| [Landscape prints above the television](compact-home-media.png) | 960 × 640 | 17.5 s |
| [The view towards the lounge](compact-home-table.png) | 960 × 640 | 24.8 s |
| [Extractor and three kitchen windows](compact-home-stove.png) | 960 × 640 | 7.1 s |
| [Kitchen artwork and cabinet](compact-home-art.png) | 960 × 640 | 7.3 s |
| [Double bed and landscape prints](compact-home-main.png) | 960 × 640 | 13.7 s |
| [Closets and doorway](compact-home-wardrobe.png) | 960 × 640 | 14.2 s |
| [Single bed and garden window](compact-home-single.png) | 960 × 640 | 16.9 s |
| [Closet and doorway](compact-home-guest.png) | 960 × 640 | 11.7 s |
| [Gallery wall](compact-home-hall.png) | 960 × 640 | 9.2 s |
| [View towards the kitchen](compact-home-passage.png) | 960 × 640 | 22.4 s |
| [Shower and laundry](compact-home-laundry.png) | 960 × 640 | 19.4 s |
| [Mirror and washbasin](compact-home-vanity.png) | 960 × 640 | 10.1 s |

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 compact-home
```

Blender saves `scenes/compact-home/compact-home-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/compact-home/compact-home-generated.png`.

```powershell
.\render.ps1 compact-home -Format Still
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/compact-home/compact-home-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/compact-home-graded.png
```

The result is `renders/compact-home-graded.png`. To skip building and rendering, use `scenes/compact-home/compact-home-exterior.png` as the input after `-i`.
