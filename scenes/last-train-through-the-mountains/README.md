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

The phase 8.1 archive is `renders/last-train-through-the-mountains/phase-8.1/route.blend`. The published files above still show phase 7. Open the working copy at frame 577 for the crossing or jump to frame 1 and play the 45-second timeline at 24 fps. A temporary survey camera follows the train outside frames 481–672. The [seven film shots](brief.md#proposed-45-second-film) come later.

The [route module](../../scripts/last-train-through-the-mountains/mountain_line.py) extends the track to 590 m. The train travels at 10.5 m/s from the western cutting across the 136 m radius viaduct, along a level station approach and into a 148 m radius curve. Three arrow markers locate the future portal, platform and rock spur at −115.6, +98 and +137 m from midspan. In this version the platform area is bare and the exhaust follows the engine provisionally.

The builder samples the body and bogie chords separately and stores linear keys for each frame. The single trailing axle uses the track tangent. Rotating the connecting rod's local axes preserved small movements near its rest angle. After reopening the saved file, the verifier checked all 1,080 frames. Peak offsets were 10.389 mm at the tread centres, 0.018 mm at the rods and 0.034 mm at the drawbars. The minimum projected end gap was 20.15 mm. The nearest sampled vegetation vertex was 2.014 m from the track centre. The [clearance check](../../scripts/last-train-through-the-mountains/check_line.py) samples mesh vertices within train height and does not test every triangle for contact.

### Phase 8.2 · Tunnel

The [wayside builder](../../scripts/last-train-through-the-mountains/wayside.py) adds a 224 m dark lining, 29 arch stones, a projecting keystone and a fictional 1908 date plate. Two spotlights parented to the locomotive sweep the rail heads. Inspect frames 230 and 271 inside the bore and 300 as the engine emerges. Each provisional steam volume becomes visible when its centre clears the mouth. Keeping the volume scale above zero avoids a failed OpenVDB render. The first review showed bare banks, so the final pass added rock ledges and small trees.

### Phase 8.3 · Skardli

Open the combined local working copy at `renders/last-train-through-the-mountains/phase-8.3/wayside.blend`. The phase 7 files above and the phase 8.1 working copy remain available. The latest build opens on the bridge at frame 577. Inspect the fictional halt from the valley at frames 730 and 790, then from the platform at 843 and 926. The train passes without stopping. The red timber building has a slate roof, a lit canopy, a ticket office signboard bearing the station name, benches and luggage. A second pass reduced the window brightness and filled the hillside behind the roof with birches and spruce.

After reopening the file, the verifier checked the rig, active cameras and first exhaust pulse across 1,080 frames. The closest sampled vertices on the platform and tunnel lining were 1.945 m and 2.602 m from the track centre within the height of the train. The minimum projected gap between vehicle ends was 20.15 mm. These are geometry checks. The cameras are still for inspection. The following pass adds motion to the water and exhaust.

### Phase 8.4 · Water, spray, steam and mist

Open `renders/last-train-through-the-mountains/phase-8.4/weather.blend` at frame 577. This local review includes the route, tunnel and station from the previous passes. The published 4K still and five-second study above remain the phase 7 pair.

The [weather module](../../scripts/last-train-through-the-mountains/weather_motion.py) gives each ribbon and foam layer a flight-time coordinate. Shifting the surface noise along this coordinate makes the pattern accelerate below the sill. Geometry Nodes move 9,536 spray streaks with gravity, crosswind and forward drag. A shared launch time keeps the four corners of each streak together. Slower noise motion in the valley mist and faster motion in the spray keep the two volumes distinct. This is procedural animation without a fluid cache.

The locomotive releases a new volume every three frames after the chimney clears the tunnel. Each of 32 volumes expands, rises and loses density over four seconds. Birth positions follow the track. The older volumes drift behind the train. A first timing test exposed a mismatch between the position and density keys. They now use the same frame numbers and hold the last invisible pose before reuse. The cylinder drain puffs follow the two crank angles during the planned wheel shot.

The [weather checks](../../scripts/last-train-through-the-mountains/check_weather.py) run with the mechanical verifier. They follow the position and density of each pulse at every frame, test the cylinder emission interval and sample the evaluated droplet trajectory, mist motion and shader drivers. This archive uses temporary cameras.

### Phase 8.5 · Seven shots

The latest local edit is `renders/last-train-through-the-mountains/phase-8.5/film.blend`. It opens at the approved crossing on frame 577. Jump to frame 1 and switch to camera view to play all seven shots. The [camera builder](../../scripts/last-train-through-the-mountains/film_cameras.py) binds a camera to each cut marker and stores the motion as linear keys. The train, weather and running gear use one continuous timeline. The [shot plan](brief.md#proposed-45-second-film) runs for 45 s at 24 fps.

Read `storyboard.png` in the same folder from left to right, one row per shot. The three columns show the first frame, a selected interior frame and the last frame.

| Frames | Lens | Camera movement | Middle image |
| --- | ---: | --- | ---: |
| 1–144 | 30 mm | Rise from the river mist past the piers and pan toward the western portal. | 80 |
| 145–288 | 44 mm | Ease to a stop as the lamps emerge from the bore. | 260 |
| 289–480 | 38 mm | Pull away from the track as the locomotive clears the tunnel. | 355 |
| 481–672 | 42 mm | Track the viaduct and pass through the original camera transform at 24 s. | 577 |
| 673–816 | 32 mm | Move low beside the crank pins and slide forward toward the cylinders. | 798 |
| 817–960 | 32 mm | Watch from the valley platform, keeping the name board in view. | 875 |
| 961–1080 | 39 mm | Rise above the last coach and hold on the empty curve. | 1015 |

The opening required a river surface under the viaduct. The bridge move exposed gaps below the old banks and foreground trees across the engine. Extended the valley floor and shortened trees along the sightlines. A short platform opposite the station keeps the train moving to screen right. A review of the final lift showed part of the roof at the edge, so the final camera aims slightly lower.

The [camera checks](../../scripts/last-train-through-the-mountains/check_cameras.py) verify all 1,080 frames after reopening the file. They test the six cuts, direction, framing, reference pose and stationary camera from frame 1056 onward. The largest camera step within a shot was 0.534 m and the largest turn was 0.0148 radians. Phase 8.6 tests the complete edit at playback speed.

### Phase 8.6 · Full playback test

Open `renders/last-train-through-the-mountains/phase-8.6/preview.mp4` locally for the complete silent edit. The seven shots run for 45 seconds at 24 fps. The phase 8.5 project was rendered unchanged. The preview uses a lower resolution and fewer samples than the final film. Check the motion of the steam and the fine foliage for shimmer, especially at Skardli.

FFprobe counted 1,080 H.264 frames at 512 × 288. The decoded frames showed no exact repeats within shots. Mean absolute RGB error against the render sequence was 2.69 levels out of 255 and 2.39 at frame 577. The local `cuts.png` pairs the last and first frames at each of the six cuts. The bottom row shows frames 1056 and 1080 during the hold on the empty track.

Real-time FFmpeg decoding completed without errors or black intervals. The only near-static interval detected was 44.125–44.667 s, inside the intentional final hold.

### Phase 8.7 · Delivery render

The full-route project disables Cycles render and viewport denoising. It keeps a fixed sampling seed, uses ray marching for volumes and limits indirect outliers to 3.0. Neither the 4K still nor the film uses temporal filtering. Natural grain remains visible in fog, shadows and foliage. The saved project opens at frame 577 with a 64-sample limit, four bounces and an adaptive threshold of 0.035.

The local `phase-8.6/stabilized/` experiment used motion-compensated averaging on preview PNGs. Its scripts and output are separate from delivery. To reproduce the unfiltered four-sample comparison on the phase 8.5 archive, append `-- --raw 576 577 578 579 580` to the preview render command.

## Build with Docker

Use the [WSL2 and Docker setup](../../docker/README.md#headless-blender-in-wsl2) with Blender 5.2.6 LTS. From the repository root run

```powershell
.\build.ps1 last-train-through-the-mountains
```

The builder creates `scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.blend`. Move previous generated outputs aside before rebuilding. All geometry and materials are procedural. The saved rig uses native Blender drivers and needs no Python callbacks at playback.

The default build produces the 1,080-frame route with seven cameras, the tunnel, station and animated weather. To reproduce the approved 120-frame study instead, start with the same generated filename free and run

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender --python scripts/last-train-through-the-mountains/build_scene.py -- --study
```

## Render the source

### Phase 8.7 · Final render commands

Build once with the command above. From the repository root use the [delivery runner](../../scripts/last-train-through-the-mountains/deliver.ps1) for the final render. The shared video preset forces denoising and eight samples. The [delivery renderer](../../scripts/last-train-through-the-mountains/render_delivery.py) retains the project settings and only halves the resolution for video.

```powershell
$scene = 'last-train-through-the-mountains'
$file = "scenes/$scene/$scene-generated.blend"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender $file --python "scripts/$scene/verify_motion.py"
.\scripts\last-train-through-the-mountains\deliver.ps1
```

The runner reads the saved generated project and writes its matching `-generated.png` (3840 × 2160) and `-generated.mp4` (1920 × 1080, 24 fps). The intermediate sequence is `renders/last-train-through-the-mountains/phase-8.7/frames/train-0001.png` through `train-1080.png`. The first measured Full HD bridge frame took 180.14 s in Blender. Frame 577 is reused by the full run.

For an interrupted render, leave the project unchanged and rerun the delivery command. A project digest prevents mixing different builds. The renderer checks PNG dimensions and the end marker before skipping existing frames. Move an incomplete image or partial movie aside before retrying. `renders/last-train-through-the-mountains/phase-8.7/times.txt` records the completed ranges. Use a fresh output directory for a revised build.

The Docker FFmpeg service encodes H.264 at CRF 16. After FFprobe checks the stream, the runner calls the shared scene verifier and [delivery comparison](../../scripts/last-train-through-the-mountains/verify_delivery.py). The comparison uses 22 decoded frames, including both sides of each cut and the 4K still downscaled to match frame 577. To repeat the checks on an existing generated export, run the delivery command with `-VerifyOnly`.

### Phase 8.6 · Full preview

Use the saved phase 8.5 edit for the first complete playback test. The [preview renderer](../../scripts/last-train-through-the-mountains/render_preview.py) reads the 45-second timeline and sets 512 × 288, four Cycles samples, two bounces and a volume step rate of two in memory. The saved project keeps its original settings. The commands below use the archived project. For a fresh build use the generated project from the previous section in place of the archived input and move the previous review folder aside.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T -v ./renders:/workspace/renders gpu renders/last-train-through-the-mountains/phase-8.5/film.blend --python scripts/last-train-through-the-mountains/render_preview.py
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -v error -n -framerate 24 -start_number 1 -i renders/last-train-through-the-mountains/phase-8.6/frames/train-%04d.png -frames:v 1080 -an -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart renders/last-train-through-the-mountains/phase-8.6/preview.mp4
New-Item -ItemType Directory -Force renders/last-train-through-the-mountains/phase-8.6/decoded
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -v error -n -i renders/last-train-through-the-mountains/phase-8.6/preview.mp4 -start_number 1 renders/last-train-through-the-mountains/phase-8.6/decoded/train-%04d.png
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender --python scripts/last-train-through-the-mountains/verify_preview.py
```

PNG sequences are stored locally under `renders/last-train-through-the-mountains/phase-8.6/frames/`. To resume the same project and settings, repeat the render command. Existing complete frames are skipped. Move any incomplete PNG out of the directory before resuming. Start with an unused output folder when changing the source or settings. The [preview verifier](../../scripts/last-train-through-the-mountains/verify_preview.py) compares each decoded frame against its source and reports changes within shots and across cuts.

### Camera and effects tests

For phase 8.5, run the verifier and [shot review](../../scripts/last-train-through-the-mountains/review_shots.py) from the repository root with no previous `shot-*.png` files in the scene directory. The renderer writes 24 PNGs beside the generated project using five Cycles samples on CUDA at 576 × 324. Pass frame numbers after `--` for a subset. The full review includes both sides of every cut and three extra checks at 420, 750 and 1056.

```powershell
$scene = 'last-train-through-the-mountains'
$file = "scenes/$scene/$scene-generated.blend"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender $file --python "scripts/$scene/verify_motion.py"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T gpu $file --python "scripts/$scene/review_shots.py"
New-Item -ItemType Directory -Force "renders/$scene/phase-8.5"
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -v error -n -pattern_type glob -i "scenes/last-train-through-the-mountains/shot-*.png" -vf "select='not(eq(n,8)+eq(n,14)+eq(n,22))',tile=3x7:padding=6:margin=6:color=0x14171c" -frames:v 1 -update 1 renders/last-train-through-the-mountains/phase-8.5/storyboard.png
```

After checking the sheet, archive the generated file as `film.blend` and the PNGs beside it. Use an unused destination for repeat reviews. Older review commands below sample the active cameras in their input file. Use the archived project from the relevant phase for its original angles.

For phase 8.4, start with an empty `scenes/last-train-through-the-mountains/weather-review/` directory or let the [review renderer](../../scripts/last-train-through-the-mountains/review_weather.py) create it. It skips existing PNGs. Use a fresh directory after any change to the project. The [exporter](../../scripts/last-train-through-the-mountains/export_weather.ps1) writes native-rate H.264 excerpts and decoded frames under `renders/last-train-through-the-mountains/phase-8.4/` and refuses to overwrite either clip. The [comparison](../../scripts/last-train-through-the-mountains/verify_weather_clips.py) reads the original and decoded frames before archiving.

```powershell
$scene = 'last-train-through-the-mountains'
$file = "scenes/$scene/$scene-generated.blend"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender $file --python "scripts/$scene/verify_motion.py"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T gpu $file --python "scripts/$scene/review_weather.py"
.\scripts\last-train-through-the-mountains\export_weather.ps1
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender --python "scripts/$scene/verify_weather_clips.py"
```

Review `portal.mp4` (289–312) and `bridge.mp4` (565–600). Each uses 576 × 324, 24 fps and four Cycles samples on CUDA. The low sample count can introduce shimmer. Archive the generated project as `weather.blend` and move the source PNG folder beside the clips after checking them.

For phases 8.2 and 8.3, run the verifier and [wayside review](../../scripts/last-train-through-the-mountains/review_wayside.py) on the default build. The eight 960 × 540 PNGs use eight Cycles samples on CUDA. Each file is named `wayside-####.png` beside the generated project. Archive the files under an unused local folder in `renders/last-train-through-the-mountains/` before repeating the review.

```powershell
$scene = 'last-train-through-the-mountains'
$file = "scenes/$scene/$scene-generated.blend"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender $file --python "scripts/$scene/verify_motion.py"
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T gpu $file --python "scripts/$scene/review_wayside.py"
```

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
| Phases 8.2–8.3 tunnel and station, eight inspection frames | 12.79 s | 103.48 s |
| Phase 8.4 weather and 60 inspection frames | 12.74 s | 767.19 s |
| Phase 8.5 seven shots and 24 inspection frames | 13.04 s | 312.82 s |
| Phase 8.6 full preview, 1,080 frames | Same phase 8.5 project | 12,927.82 s |

The preview render took 3 h 35 min 28 s including Docker startup, excluding encoding and verification. A five-frame timing pass took 62.93 s before the full run. After the first frame, the sampled bridge, driving wheels, portal and station frames took 13.15, 11.38, 10.40 and 12.61 s respectively. These measurements apply to preview settings only.

The phase 8.4 render time excludes H.264 encoding. Decoded frames differed from the PNGs by a mean absolute 2.17 RGB levels for the bridge and 2.05 for the portal on a 0–255 scale. The first visible pulse outside the tunnel appears at frame 295. Cylinder emission was checked numerically across the timeline. Neither excerpt includes the wheel close-up.

## Post-processing

For an optional grade of the existing local study, run `.\postprocess.ps1 last-train-through-the-mountains -Profile Cinematic` from the repository root. The input is `scenes/last-train-through-the-mountains/last-train-through-the-mountains.mp4` and the export is `renders/last-train-through-the-mountains/last-train-through-the-mountains-cinematic.mp4`. Use `-Source Generated` to process the generated study instead.

Use the [Docker FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to make a 1080p copy of the existing still without rebuilding. The original stays unchanged.

```powershell
New-Item -ItemType Directory -Force renders/last-train-through-the-mountains
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/last-train-through-the-mountains/last-train-through-the-mountains.png -vf scale=1920:1080:flags=lanczos -update 1 renders/last-train-through-the-mountains/preview.png
```
