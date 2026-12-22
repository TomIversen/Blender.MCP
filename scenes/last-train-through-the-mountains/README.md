# The Last Train Through the Mountains

A coal-fired locomotive pulls claret coaches across a curved granite viaduct at dusk. Look through the arch ahead of the engine to see the waterfall below the track.

<img src="last-train-through-the-mountains.png" alt="A black steam locomotive crossing a stone viaduct beside a waterfall in an autumn valley" width="320">

[Blender project](last-train-through-the-mountains.blend) · [4K still](last-train-through-the-mountains.png) · [Builder](../../scripts/last-train-through-the-mountains/build_scene.py)

Frame 1 uses the approved crossing composition. The [five-second motion study](last-train-through-the-mountains.mp4) tests the running gear on the existing viaduct. The [scene brief](brief.md) describes the full 45-second film planned for phase 8.

## Scene development

All passes use the same 42 mm camera. The lighting changes in phase 6. Compare the cliff beside the waterfall, the trees at the left abutment and the stone courses above the nearest arch.

| Phase | Work and review |
| --- | --- |
| 1 · Composition | Placed the locomotive, tender and four coaches on a curved viaduct. Lowered the near bank to clear the engine and moved the waterfall into the arch ahead of it. Approved as the base composition. |
| 2 · Woodland and terrain | Modelled layered gneiss, moss, scree and wooded ledges. Replaced the simple crowns with 2,963 linked instances of four spruce and five birch meshes. The cliff still showed rectangular blocks beside the falls. |
| 2.1 · Weathered cliffs | Tapered the ledges into the wall, folded the strata and added mineral flecks and dark runoff streaks. Kept the trees at their original elevations and adjusted their depth to follow the new rock. Approved for the next phase. |
| 3 · Viaduct | Cut irregular granite faces over recessed mortar, continued the courses around the piers and set projecting keystones at the arch crowns. Added drain outlets, runoff stains and lichen. Check the shaded sides of the piers and the arch framing the waterfall. |
| 3 · Track | Added rusted rail webs, polished running surfaces, oak sleepers, tie plates, spikes and a wrought iron guard. A close view exposed sparse ballast, so five linked gravel patches now repeat at two-sleeper intervals. Measured 1,435 mm between the rail heads in the saved project. |
| 4 · Engine and tender | Gave the fictional engine number 47. Added open spokes and counterweights, separate rods, copper feed pipes, valve wheels, a glazed cab with crew and a riveted tender loaded with broken coal. Used a dry finish on the smokebox and a reflective coating on the boiler. |
| 4 · Passenger coaches | Replaced flat luminous panels with recessed glazing, seats, curtains and passengers. The first camera test showed mostly dark partitions. Moved the lit surfaces closer to the glass and varied the compartment lighting. Added curved roofs, vents and sprung bogie details. |

### Phase 5 · Water, steam and atmosphere

Five channels cross an uneven rock sill at different speeds. The builder samples the falling water at equal time intervals so the strands stretch as they accelerate. The first test showed a hard lower edge. Varying the breakup distance, adding translucent foam behind the main streams and scattering 19,072 droplet streaks softened the transition into the mist.

The steam rises in 22 overlapping pulses. Older pulses spread out and thin above the coaches. A separate layer of cool mist gathers below the arches. Compare the dark rock between the falls and the headlamps, the plume above the cab and the visibility of the lower piers.

Phase 5 posed the water and exhaust for a still. Inspect the three collections beginning with `05` to edit the falls, gorge air and exhaust independently.

### Phase 6 · Still for approval

Kept the camera and all mesh placements fixed. Lowered the direct sun, cooled the skylight and added two broad area lights. The warm light behind the train catches the steam and boiler trim. The cooler light in front brings out the dark paint and wheel rims. The first test gave the cab roof a strong reflection, so the final pass reduced the backlight and its specular contribution.

The saved compositor applies a subtle Fog Glow to bright lamps and balances the colour of shadows and highlights. The AgX High Contrast look uses +0.11 stops of exposure. Review the handrail against the boiler, passenger silhouettes against the compartment lights and the separation between spray and rock. The grade is part of the source render. The 4K PNG contains no pure black pixels. All 37 pure white pixels fall within the headlamp area.

### Phase 7 · Running gear

After approval of the phase 6 still, the train received a five-second test on the 136 m radius bridge. Frames 1–36 show the crossing. At frame 37 a tracking camera cuts to the driving wheels and follows them through frame 120. The exhaust follows the engine with older pulses lagging behind. The waterfall and spray remain static in this mechanical test.

In Blender, select `Railway | travel in metres` in `03 | Mountain express`. Its `distance` property has two linear keys. The train advances 3.45 m/s at 24 fps. Each wheel rotates by the distance divided by its radius. The opposing cranks are a quarter turn apart. Fixed-length connecting rods move the pistons along horizontal slide bars. The vehicle bodies span chords of the circle and the bogies follow their local tangents.

The first clearance check found 39 mm of overlap between conservative end envelopes. Increased spacing and shortened the tender buffers. The [mechanical verifier](../../scripts/last-train-through-the-mountains/verify_motion.py) checks all 120 frames, including both sides of the running gear, the 27 wheelsets and the five drawbars. The closest projected end gap is 20 mm. The largest tread-centre offset is 10.41 mm. This is a geometric check of the test curve, not a collision simulation.

### Phase 8.1 · Mountain route

The local working copy is `renders/last-train-through-the-mountains/phase-8.1/route.blend`. The published files above still show phase 7. Open the working copy at frame 577 for the crossing or jump to frame 1 and play the 45-second timeline at 24 fps. A temporary survey camera follows the train outside frames 481–672. The [seven film shots](brief.md#proposed-45-second-film) come later.

The [route module](../../scripts/last-train-through-the-mountains/mountain_line.py) extends the track to 590 m. The train travels at 10.5 m/s from the western cutting across the 136 m radius viaduct, along a level station approach and into a 148 m radius curve. Three arrow markers locate the future portal, platform and rock spur at −115.6, +98 and +137 m from midspan. The next step is the tunnel in phase 8.2. The platform area is bare and the exhaust follows the engine provisionally.

The builder samples the body and bogie chords separately and stores linear keys for each frame. The single trailing axle uses the track tangent. Rotating the connecting rod's local axes preserved small movements near its rest angle. After reopening the saved file, the verifier checked all 1,080 frames. Peak offsets were 10.389 mm at the tread centres, 0.018 mm at the rods and 0.034 mm at the drawbars. The minimum projected end gap was 20.15 mm. The nearest sampled vegetation vertex was 2.014 m from the track centre. The [clearance check](../../scripts/last-train-through-the-mountains/check_line.py) samples mesh vertices within train height and does not test every triangle for contact.

## Build with Docker

Use the [WSL2 and Docker setup](../../docker/README.md#headless-blender-in-wsl2) with Blender 5.2.6 LTS. From the repository root run

```powershell
.\build.ps1 last-train-through-the-mountains
```

The builder creates `scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.blend`. Move previous generated outputs aside before rebuilding. All geometry and materials are procedural. The saved rig uses native Blender drivers and needs no Python callbacks at playback.

The default build now produces the 1,080-frame route. To reproduce the approved 120-frame study instead, start with the same generated filename free and run

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender --python scripts/last-train-through-the-mountains/build_scene.py -- --study
```

## Render the source

For phase 8.1, check the saved route and render six 768 × 432 inspection frames with five Cycles samples on CUDA. The [review script](../../scripts/last-train-through-the-mountains/review_route.py) writes `route-0001.png`, `route-0316.png`, `route-0577.png`, `route-0827.png`, `route-0965.png` and `route-1080.png` beside the generated file. Move these local previews and the working copy to an unused folder under `renders/` after inspection.

```powershell
$scene = 'last-train-through-the-mountains'
$file = "scenes/$scene/$scene-generated.blend"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender $file --python "scripts/$scene/verify_motion.py"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T gpu $file --python "scripts/$scene/review_route.py"
```

To render the generated project and verify its matching `-generated.png` in the same directory, run

```powershell
.\render.ps1 last-train-through-the-mountains -Format Still
.\verify.ps1 last-train-through-the-mountains -Format Still
```

For the `--study` build only, use these commands to render the silent 640 × 360 H.264 study at eight Cycles samples per frame. The [study renderer](../../scripts/last-train-through-the-mountains/render_study.py) changes resolution only in memory. The shared video verifier expects 1080p, so use the [study verifier](../../scripts/last-train-through-the-mountains/verify_study.py) for this export. Start with an unused review folder.

```powershell
$scene = 'last-train-through-the-mountains'
$base = "scenes/$scene/$scene-generated"
$review = "renders/$scene/$scene-generated"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender "$base.blend" --python "scripts/$scene/verify_motion.py"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T gpu "$base.blend" --python "scripts/$scene/render_study.py"
New-Item -ItemType Directory -Force $review
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -v error -n -i "$base.mp4" "$review/review-%03d.png"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender "$base.blend" --python "scripts/$scene/verify_study.py"
```

Git ignores local MP4 files. The decoded PNGs go under `renders/` for inspection. The first decoded frame differed from the downscaled 4K still by a mean absolute 6.88 levels per RGB channel on a 0–255 scale. Frames 36 and 37 show the camera cut. Frames 46, 55, 79 and 120 show the rods at different points in the stroke.

The 3840 × 2160 still uses Cycles on a Quadro RTX 4000 with CUDA. Phase 6 raises the sample limit from 40 to 64, lowers the adaptive threshold from 0.045 to 0.035 and runs the compositor on the CPU. Timings include Docker startup. Design and scripting time was not tracked.

| Pass | Build | Render |
| --- | ---: | ---: |
| Original | 4.42 s | 478.55 s |
| Woodland and terrain | 7.21 s | 457.34 s |
| Weathered cliffs | 7.90 s | 403.45 s |
| Viaduct and track | 9.82 s | 511.59 s |
| Engine, tender and coaches | 10.16 s | 416.79 s |
| Water, steam and atmosphere | 10.38 s | 557.03 s |
| Lighting and 4K review | 10.31 s | 1,108.93 s |
| Running gear and revised 4K still | 10.38 s | 1,254.50 s |
| Five-second motion study | Same project | 1,187.87 s |
| Phase 8.1 route and six inspection frames | 14.08 s | 80.97 s |

## Post-processing

For an optional grade of the existing local study, run `.\postprocess.ps1 last-train-through-the-mountains -Profile Cinematic` from the repository root. The input is `scenes/last-train-through-the-mountains/last-train-through-the-mountains.mp4` and the export is `renders/last-train-through-the-mountains/last-train-through-the-mountains-cinematic.mp4`. Use `-Source Generated` to process the generated study instead.

Use the [Docker FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to make a 1080p copy of the existing still without rebuilding. The original stays unchanged.

```powershell
New-Item -ItemType Directory -Force renders/last-train-through-the-mountains
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/last-train-through-the-mountains/last-train-through-the-mountains.png -vf scale=1920:1080:flags=lanczos -update 1 renders/last-train-through-the-mountains/preview.png
```
