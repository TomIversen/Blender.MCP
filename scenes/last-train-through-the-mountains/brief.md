# The Last Train Through the Mountains

*Det siste toget gjennom fjellene*

The last passenger train of the day crosses a Norwegian mountain valley in October. The sun has already left the river. It still catches the birches above the gorge and a thin line of brass along the boiler. As the train rounds the bend, the last warm window disappears and the valley falls quiet.

Aim for the scale and texture of a photograph taken from the opposite hillside. Draw on the stone arches of Kylling bru on the Raumabanen and the steep waterfall country along the Flåmsbana. The route is fictional.

## The still

Use the [current 4K frame](last-train-through-the-mountains.png) as the starting composition. Keep the 42 mm lens for the first comparison. The train travels left to right. Show enough of the locomotive's front to see both lamps and enough of its side to read the driving wheels. Leave open track ahead of the engine.

Frame the engine halfway across the valley. Let the curve carry the dark red coaches back into the trees on the left. Keep the waterfall visible through the arch ahead of the engine, with a strip of dark rock separating the white water from the headlamps. The steam should trail over the roofs without hiding the windows.

At thumbnail size, the eye should find the engine first, then follow the coaches into the distance. At full resolution, check the wheel contact, the stone joints and the way individual branches break up the ridge line.

## The train

Keep the black locomotive, coal tender and four claret coaches. Give the smokebox a dry, sooty finish. Let the painted boiler reflect the sky and reserve sharper highlights for worn handrails, wheel rims and oily linkages. Add visible pipe joints, valves and fasteners where the close shot will pass.

Give the windows depth with recessed frames, glass reflections and warm light from inside the compartments. Vary the seating, curtains and passenger silhouettes. Leave a few compartments dim so the coaches do not read as a continuous strip of lamps.

For motion, separate the wheels, crank pins and rods from the body meshes. Drive wheel rotation from distance travelled divided by wheel radius. Keep each coupling rod attached to its pins throughout a full revolution. Place each coach from the positions of its two bogies on the curve and check the gaps between buffers at the tightest bend.

## The crossing

Continue the rails from a dark tunnel on the approach side, across the curved granite viaduct and past a small timber station on the far bank. Leave enough track beyond the station for the entire train to disappear behind a rock spur. Check the route at playback speed before detailing the new terrain.

Keep the arch stones aligned with the curve of each vault. Darken the masonry beneath drainage outlets and along damp joints. Add chipped corners, patches of lichen and a narrow ledge where water collects. Set the sleepers into coarse ballast and give the rails polished tops and rusted sides.

## Forest, water and evening light

- Break up the faceted cliff faces with ledges, fractured rock and wet seams. Anchor trees in soil pockets and show exposed roots on the steeper slopes.
- Group dark spruce on sheltered slopes and golden birches along exposed edges. Vary crown shape, branch density and leaf colour within each group. Refine the nearest foliage first.
- Show the stream flowing over an uneven rock lip. Split the falling water into strands that widen into spray and disappear into mist below the arches.
- Let fresh exhaust rise in short pulses, then drift back and disperse. Keep the older plume suspended over the track as the engine moves on.
- Keep the shaded gorge cool and the last direct light warm. Preserve detail in the black boiler and the illuminated windows through every cut.

## Proposed 45-second film

Keep the train moving left to right across cuts. Match its speed and wheel phase between the wide view and the mechanical close-up.

| Time | Frames at 24 fps | Picture and movement |
| --- | --- | --- |
| 0–6 s | 1–144 | Glide above the river through low mist. Reveal the piers, then rise toward the tunnel mouth. |
| 6–12 s | 145–288 | Settle on the dark portal. Two lamps appear and pick out the wet rails. |
| 12–20 s | 289–480 | Let the engine emerge into the light. A fresh plume rolls back over the tender. |
| 20–28 s | 481–672 | Track alongside the viaduct from across the valley. Match the approved still near the middle of the crossing. |
| 28–34 s | 673–816 | Cut low beside the driving wheels. Follow the crank pins through several revolutions as steam escapes below the cylinders. |
| 34–40 s | 817–960 | Watch from the platform as the train passes the small station without stopping. |
| 40–45 s | 961–1080 | Rise above the roofline. Let the last coach slip behind the spur and hold briefly on the empty track. |

## Blender build and review

The [current project](last-train-through-the-mountains.blend) includes the approved crossing composition and a five-second running gear study. The [phase 8.1 working copy](README.md#phase-81--mountain-route) extends the railway to 590 m. The [tunnel and station](README.md#phase-82--tunnel) are ready for review. The [weather pass](README.md#phase-84--water-spray-steam-and-mist) animates water, spray, exhaust and valley mist. The [seven-shot edit](README.md#phase-85--seven-shots) is available as a [45-second local preview](README.md#phase-86--full-playback-test). The full-resolution export is pending review.

1. Refine the still in Blender 5.2.6 LTS using the [Docker workflow](README.md#build-with-docker) and [Python builder](../../scripts/last-train-through-the-mountains/build_scene.py). Use Blender MCP for live inspection when connected. Review the revised Cycles render at 3840 × 2160 before committing to the film.
2. Once the still is approved, test the full route with a low-resolution animation. Check wheel contact, couplings, foliage clearance and continuity across cuts. Time representative frames with dense steam and close foliage before scheduling the full render.
3. Save the animated project at the chosen crossing frame. Render the 4K PNG and the 1920 × 1080 H.264 MP4 from that same project. Verify 1,080 frames at 24 fps. Compare the PNG with the corresponding decoded film frame and inspect both sides of every cut for jumps or flicker.
