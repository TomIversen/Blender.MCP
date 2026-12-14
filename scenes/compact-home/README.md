# Compact Home 70

[Room tour](tour.html) · [Blender project](compact-home.blend) · [Dimensioned plan](../../compact-home-70m2.png) · [Build commands](../../scripts/README.md#compact-home-70)

This two-bedroom concept places a 10 × 7 m home in a Thai village garden. Palms, flowering vines and woven pendant lamps frame an 8 × 3.2 m terrace. Seven timber treads lead up to the deck, which forms the final landing 1.20 m above grade. The interior area includes partitions and excludes the terrace. The pier layout, floor height and roof are illustrative. Local flood levels and structural performance have not been assessed.

<img src="compact-home-exterior.png" alt="Raised timber house among palms with seven steps to a covered terrace" width="320">
<img src="compact-home-porch.png" alt="Flowering vines on an open timber trellis behind the terrace sofa" width="320">
<img src="compact-home-kitchen.png" alt="Suspended extractor above the cooktop and green tiled wall" width="320">

Open the tour locally and choose a room or use the arrow keys. In Blender, collection 24 contains 18 cameras named `Tour |` followed by a view name. Select a camera and press Ctrl + Numpad 0 to see its view.

Collections 14–18 hold the opaque terrace roof, three indoor AC units, curtains, low railing and stationary dining fan. Collections 19–23 add the raised floor, trellis, garden setting, extractor and room details. Collection 25 adds two 36 × 68 cm windows beside the extractor with oak sills and raised linen blinds. Both openings start 5 cm above the worktop, 98.8 cm above the floor. The former wide opening is hidden. The house now has nine visible windows, including the original sink window. The extractor and AC units are visual models without service routes.

[Builder](../../scripts/compact-home/build_scene.py) · [Village extension](../../scripts/compact-home/village.py) · [Live MCP](../../scripts/compact-home/show_live.py) · [View selector](../../scripts/compact-home/select_view.py) · [Village checks](../../scripts/compact-home/verify_village.py)

## Measured times

Building and saving took 7.9 s. The sofa view uses a 19 mm lens 1.15 m above the deck. All views were rendered from the same saved project after lowering the two windows by the cooktop. Blender 5.3.1 rendered all 22 images with Cycles on the CPU. Times include startup. Design, scripting and live MCP time were untracked.

| View | Pixels | Render |
| --- | --- | --- |
| [Raised house and garden](compact-home-exterior.png) | 1800 × 1200 | 19.0 s |
| [Furnished section](compact-home.png) | 1800 × 1440 | 18.5 s |
| [Overhead plan](compact-home-plan.png) | 1800 × 1440 | 19.3 s |
| [The garden entrance](compact-home-deck.png) | 1800 × 1200 | 22.5 s |
| [Sink and cooking area](compact-home-kitchen.png) | 1800 × 1200 | 27.1 s |
| [Dining table and ceiling fan](compact-home-dining.png) | 1800 × 1200 | 28.1 s |
| [Window seat and sofa](compact-home-lounge.png) | 1800 × 1200 | 30.2 s |
| [Overhead layout](compact-home-bath.png) | 1200 × 1200 | 14.5 s |
| [Seven steps to the terrace](compact-home-steps.png) | 960 × 640 | 5.6 s |
| [Climbing screen and seating](compact-home-porch.png) | 960 × 640 | 6.4 s |
| [View from the terrace sofa](compact-home-sofa.png) | 1800 × 1200 | 23.5 s |
| [Landscape prints above the television](compact-home-media.png) | 960 × 640 | 7.4 s |
| [The view towards the lounge](compact-home-table.png) | 960 × 640 | 7.4 s |
| [Extractor and paired kitchen windows](compact-home-stove.png) | 960 × 640 | 7.2 s |
| [Double bed and landscape prints](compact-home-main.png) | 960 × 640 | 7.6 s |
| [Closets and doorway](compact-home-wardrobe.png) | 960 × 640 | 7.7 s |
| [Single bed and garden window](compact-home-single.png) | 960 × 640 | 7.8 s |
| [Closet and doorway](compact-home-guest.png) | 960 × 640 | 8.0 s |
| [Gallery wall](compact-home-hall.png) | 960 × 640 | 7.7 s |
| [View towards the kitchen](compact-home-passage.png) | 960 × 640 | 7.6 s |
| [Shower and laundry](compact-home-laundry.png) | 960 × 640 | 8.5 s |
| [Mirror and washbasin](compact-home-vanity.png) | 960 × 640 | 8.4 s |
