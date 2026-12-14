# Compact Home 70

A low larch and graphite railing leaves the full garden stair open. The front door opens from the living room onto an 8 × 3.2 m timber terrace. A translucent lean-to roof spans the deck on four larch posts. A lounge and dining benches flank a clear route to the garden steps. Vertical larch and a charcoal standing seam roof frame the large windows. This is a design concept.

<img src="compact-home-exterior.png" alt="A small timber house with a pitched metal roof and covered garden terrace" width="320">
<img src="compact-home-deck.png" alt="The open green door between the lounge and terrace table" width="320">

[Blender project](compact-home.blend) · [Garden view](compact-home-exterior.png) · [Terrace](compact-home-deck.png) · [Cutaway](compact-home.png) · [Overhead plan](compact-home-plan.png) · [Bathroom](compact-home-bath.png) · [Living room](compact-home-lounge.png) · [Kitchen](compact-home-kitchen.png)

In plan view, the shower occupies the upper left corner of the bathroom and the washer sits to its right. The vanity sits opposite the bathroom door. The right gable window is centered above the toilet.

Collection 15 contains three wall-mounted indoor AC units. The indoor units sit above both bedroom windows and the smaller side window in the living room. The modeled units have 87 mm of space above them. Actual installation clearances depend on the chosen equipment. The AC symbols on the sketch indicate indoor units only. Outdoor equipment and pipe routes are not modeled.

Collection 16 holds two gathered curtain panels per window, including the new window above the kitchen counter facing the garden. Collection 17 holds four railing sections, with 2.10 m between the inner post shoes. The [finishes check](../../scripts/compact-home/verify_finishes.py) checks all eight curtain pairs, the new opening, indoor unit placement and stair clearance.

The [interior sketch](../../compact-home-70m2.png) measures 10 × 7 m inside the exterior walls, including partitions. The 25.6 m² terrace is additional. Collections 11–13 hold the terrace, cladding and garden. Toggle collection 14 to show or hide the terrace canopy. Hide collections 03, 04, 12 and 14 to see the interior. The [view selector](../../scripts/compact-home/select_view.py) also adjusts the camera to include the terrace.

[Build script](../../scripts/compact-home/build_scene.py) · [MCP script](../../scripts/compact-home/show_live.py) · [Commands](../../scripts/README.md#compact-home-70)

| Step | Measured time |
| --- | --- |
| Build and save | 6.7 s |
| Garden view, 1800 × 1200 | 81.2 s |
| Terrace, 1800 × 1200 | 47.3 s |
| Cutaway, 1800 × 1440 | 38.3 s |
| Plan, 1800 × 1440 | 42.3 s |
| Bathroom, 1200 × 1200 | 45.5 s |
| Kitchen, 1800 × 1200 | 55.3 s |
| Living room, 1800 × 1200 | 117.5 s |

Blender 5.3.1 rendered all views with Cycles on the CPU. Times include startup. Some renders ran concurrently. Design, scripting and live MCP time were untracked.
