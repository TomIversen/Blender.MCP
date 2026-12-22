# The Last Train Through the Mountains

A coal-fired locomotive pulls claret coaches across a curved granite viaduct at dusk. Look through the arch ahead of the engine to see the waterfall below the track.

<img src="last-train-through-the-mountains.png" alt="A black steam locomotive crossing a stone viaduct beside a waterfall in an autumn valley" width="320">

[Blender project](last-train-through-the-mountains.blend) · [4K still](last-train-through-the-mountains.png) · [Builder](../../scripts/last-train-through-the-mountains/build_scene.py)

The train is posed for one frame for visual review. The [scene brief](brief.md) describes the composition and the proposed 45-second film.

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

The water and exhaust are static poses for this frame. The film will need continuous changes in the flow and plume over time. Inspect the three collections beginning with `05` to edit the falls, gorge air and exhaust independently.

### Phase 6 · Still for approval

Kept the camera and all mesh placements fixed. Lowered the direct sun, cooled the skylight and added two broad area lights. The warm light behind the train catches the steam and boiler trim. The cooler light in front brings out the dark paint and wheel rims. The first test gave the cab roof a strong reflection, so the final pass reduced the backlight and its specular contribution.

The saved compositor applies a subtle Fog Glow to bright lamps and balances the colour of shadows and highlights. The AgX High Contrast look uses +0.11 stops of exposure. Review the handrail against the boiler, passenger silhouettes against the compartment lights and the separation between spray and rock. The grade is part of the source render. The 4K PNG contains no pure black pixels. All 37 pure white pixels fall within the headlamp area.

### Planned work

7. Rig the wheelsets, rods and bogies. Check wheel contact and coupler clearance through the curve.
8. Extend the route to the tunnel and station, then animate and verify the [seven shots](brief.md#proposed-45-second-film).

## Build with Docker

Use the [WSL2 and Docker setup](../../docker/README.md#headless-blender-in-wsl2) with Blender 5.2.6 LTS. From the repository root run

```powershell
.\build.ps1 last-train-through-the-mountains
```

The builder creates `scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.blend`. Move previous generated outputs aside before rebuilding. All geometry and materials are procedural. The steam and spray use static noise volumes.

In Blender, expand `03 | Mountain express` and select a vehicle's parent empty to move the entire assembly. The six vehicles have 27 separate wheelsets. All reach rail height in the still. The largest lateral offset between a tread centre and the curved rail centre is 59 mm. The builder poses the wheelsets and rods for the still. Recheck their alignment and clearance throughout the curve when rigging.

## Render the source

To render the generated project and verify its matching `-generated.png` in the same directory, run

```powershell
.\render.ps1 last-train-through-the-mountains -Format Still
.\verify.ps1 last-train-through-the-mountains -Format Still
```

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

## Post-processing

Use the [Docker FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to make a 1080p copy of the existing still without rebuilding. The original stays unchanged.

```powershell
New-Item -ItemType Directory -Force renders/last-train-through-the-mountains
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/last-train-through-the-mountains/last-train-through-the-mountains.png -vf scale=1920:1080:flags=lanczos -update 1 renders/last-train-through-the-mountains/preview.png
```
