# Scene scripts

Each scene uses matching folders under [`scripts/`](.) and [`scenes/`](../scenes/). Run the commands below from the repository root with Blender 5.2.

Build any scene with `.\build.ps1 <scene-slug>` in PowerShell. Use the scene folder name. The [Docker guide](../docker/README.md) covers the PowerShell wrappers, CUDA rendering and generated files on Windows.

## Docker MCP builds

The [MCP server and client](../docker/flight_mcp.py) use the Python MCP SDK over standard input and output on Windows. The server runs the PowerShell build wrapper and reopens the saved project in Blender in Docker. It supports the four flights below, the [Animated New Year Card](#animated-new-year-card), [Ember Dragon](#ember-dragon), [Cinder Dragon](#cinder-dragon), [Gale Dragon](#gale-dragon), [The Viking Longhouse](#the-viking-longhouse), [Dragon Phone Stand](#dragon-phone-stand) and [The Dragon's Egg](#the-dragons-egg). It needs no desktop Blender session, network listener or client configuration change.

Install PowerShell 7 and uv alongside the [WSL2 Docker setup](../docker/README.md#install-or-rebuild-the-image). On a fresh machine, omit `--offline` on the first call so uv can cache the MCP 1.x SDK. Use `build` for a fresh build and readback, or `check` for an existing generated project. To connect another stdio MCP client, pass `server` in place of both scene and mode.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py nostromo-night-shift build
```

The builders share [geometry and lighting tools](flight_tools.py). Each scene guide includes the render, [film verification](check_flight.py) and grading commands.

- [Nostromo on the Night Shift](../scenes/nostromo-night-shift/README.md) · [nostromo-night-shift](nostromo-night-shift/build_scene.py)
- [Endurance over an Ice Moon](../scenes/endurance-ice-moon/README.md) · [endurance-ice-moon](endurance-ice-moon/build_scene.py)
- [Discovery One in Profile](../scenes/discovery-one/README.md) · [discovery-one](discovery-one/build_scene.py)
- [Serenity at a Desert Outpost](../scenes/serenity-desert-outpost/README.md) · [serenity-desert-outpost](serenity-desert-outpost/build_scene.py)

## Serpent Guards

The [builder](serpent-guards/build_scene.py) creates five guards in individual collections and a temple. The [exporter](serpent-guards/print_models.py) creates and checks five 150 mm figures from the saved project. See the [scene guide](../scenes/serpent-guards/README.md) for the STL preview and individual export options.

```powershell
.\build.ps1 serpent-guards
.\render.ps1 serpent-guards -Format Still
.\verify.ps1 serpent-guards -Format Still
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T blender scenes/serpent-guards/serpent-guards-generated.blend -P scripts/serpent-guards/print_models.py -- all
```

## A Year in Thirty Seconds

The [builder](a-year-in-thirty-seconds/build_scene.py) creates a lakeside maple, mountain ridges and the changing light. The [motion script](a-year-in-thirty-seconds/motion.py) animates buds, leaves and petals. The [scene check](a-year-in-thirty-seconds/inspect.py) tests the fixed composition, leaf growth and snow contact. See the [scene guide](../scenes/a-year-in-thirty-seconds/README.md) for seasonal previews and export commands.

```powershell
.\build.ps1 a-year-in-thirty-seconds
.\render.ps1 a-year-in-thirty-seconds
.\verify.ps1 a-year-in-thirty-seconds
```

## The Impossible Machine

The [builder](the-impossible-machine/build_scene.py) creates the kitchen and coffee machine. The [motion script](the-impossible-machine/motion.py) controls the chain reaction and camera. The [scene check](the-impossible-machine/inspect.py) tests contacts, gear motion and the pour across 1,080 frames. See the [scene guide](../scenes/the-impossible-machine/README.md) for inspection and export commands.

```powershell
.\build.ps1 the-impossible-machine
.\render.ps1 the-impossible-machine
.\verify.ps1 the-impossible-machine
```

## The Hidden Submarine

The [builder](the-hidden-submarine/build_scene.py) creates Finch, the kelp forest and the submerged observatory. The [animation](the-hidden-submarine/motion.py) runs for 720 frames at 24 fps. The [shot check](the-hidden-submarine/inspect.py) tests the dome and searchlights across the saved timeline. See the [scene guide](../scenes/the-hidden-submarine/README.md) for the review and export steps.

```powershell
.\build.ps1 the-hidden-submarine
.\render.ps1 the-hidden-submarine
.\verify.ps1 the-hidden-submarine
```

## Dragon Phone Stand

The [builder](dragon-phone-stand/build_scene.py) creates a one-piece cradle and a separate cased phone. The [inspector](dragon-phone-stand/inspect.py) exports and checks the STL. See the [print notes](../scenes/dragon-phone-stand/README.md) for the [fit test](dragon-phone-stand/fit.py) and both render commands.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py dragon-phone-stand build
.\render.ps1 dragon-phone-stand -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py dragon-phone-stand preview
.\verify.ps1 dragon-phone-stand -Format Still
```

## The Dragon's Egg

The [builder](the-dragons-egg/build_scene.py) combines [Ember’s distance fields](ember-dragon/field.py) with the layer shaping used for Cinder. The [inspector](the-dragons-egg/inspect.py) checks the STL and renders a single-colour view. See the [print notes](../scenes/the-dragons-egg/README.md) for the cross-section test.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-dragons-egg build
.\render.ps1 the-dragons-egg -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-dragons-egg preview
.\verify.ps1 the-dragons-egg -Format Still
```

## The Viking Longhouse

The [builder](the-viking-longhouse/build_scene.py) keeps the hall and lift-off roof editable. The [inspector](the-viking-longhouse/inspect.py) exports four millimetre STL files, including a pair of test corners, and checks clearances. The [print guide](../scenes/the-viking-longhouse/README.md) covers orientation, fit and layer checks.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-viking-longhouse build
.\render.ps1 the-viking-longhouse -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py the-viking-longhouse preview
.\verify.ps1 the-viking-longhouse -Format Still
```

## Gale Dragon

The [builder](gale-dragon/build_scene.py) uses [Ember's distance fields](ember-dragon/field.py) to join a landing dragon to a small plinth. The [MCP inspection](gale-dragon/inspect.py) checks the geometry, exports and reimports the STL, and estimates the centre of mass for uniform density. See the [print notes](../scenes/gale-dragon/README.md) for support placement.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py gale-dragon build
.\render.ps1 gale-dragon -Format Still
.\verify.ps1 gale-dragon -Format Still
```

## Cinder Dragon

The [builder](cinder-dragon/build_scene.py) uses [Ember's distance fields](ember-dragon/field.py) and limits outward growth between layers. The [inspector](cinder-dragon/inspect.py) checks the exported STL and measures overhangs against Ember. See the [print notes](../scenes/cinder-dragon/README.md).

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py cinder-dragon build
.\render.ps1 cinder-dragon -Format Still
.\verify.ps1 cinder-dragon -Format Still
```

## Ember Dragon

The [builder](ember-dragon/build_scene.py) sculpts a seated dragon in millimetres using [distance fields](ember-dragon/field.py). The [inspector](ember-dragon/inspect.py) exports the selected print mesh and checks the reimported STL. See the [print notes](../scenes/ember-dragon/README.md) for dimensions and support placement.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py ember-dragon build
.\render.ps1 ember-dragon -Format Still
.\verify.ps1 ember-dragon -Format Still
```

## X-wing at First Light

Run `.\build.ps1 x-wing-at-first-light` to build the [fighter and animated apron](x-wing-at-first-light/build_scene.py). The [render instructions](../scenes/x-wing-at-first-light/README.md#render-the-source) include [motion checks](x-wing-at-first-light/verify_motion.py) and [film verification](x-wing-at-first-light/check_video.py).

## USS Enterprise in Drydock

Run `.\build.ps1 enterprise-drydock` to create the [ship, orbital dock and inspection flight](enterprise-drydock/build_scene.py). The [render instructions](../scenes/enterprise-drydock/README.md#render-the-source) include the [camera and spotlight check](enterprise-drydock/verify_motion.py) and [film comparison](enterprise-drydock/check_video.py).

## Millennium Falcon

Run `.\build.ps1 millennium-falcon` for the [editable exterior](../scenes/millennium-falcon/README.md). The [builder](millennium-falcon/build_scene.py) creates all geometry and materials. Follow the [render and verification instructions](../scenes/millennium-falcon/README.md#render-the-source).

## USS Voyager

Run `.\build.ps1 uss-voyager` to generate the [ship](../scenes/uss-voyager/README.md) with the [procedural builder](uss-voyager/build_scene.py). Follow the [still rendering and verification steps](../scenes/uss-voyager/README.md#render-the-source).

## The Last Train Through the Mountains

Use Blender 5.2.6 LTS and CUDA for the [45-second film](../scenes/last-train-through-the-mountains/README.md#final-files). The [builder](last-train-through-the-mountains/build_scene.py) assembles the [route](last-train-through-the-mountains/mountain_line.py), [tunnel and station](last-train-through-the-mountains/wayside.py), [weather](last-train-through-the-mountains/weather_motion.py) and [seven cameras](last-train-through-the-mountains/film_cameras.py).

For a fresh build, follow the [output and restart instructions](../scenes/last-train-through-the-mountains/README.md#render-the-source). Run from the repository root with the generated names free.

```powershell
.\build.ps1 last-train-through-the-mountains
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/last-train-through-the-mountains/last-train-through-the-mountains-generated.blend --python scripts/last-train-through-the-mountains/verify_motion.py
.\scripts\last-train-through-the-mountains\deliver.ps1
```

The [delivery runner](last-train-through-the-mountains/deliver.ps1) keeps denoising off and checks the 4K still and Full HD movie. Use `-VerifyOnly` with the existing generated outputs and frame archive. See the [preview commands](../scenes/last-train-through-the-mountains/development.md#phase-86--full-preview), [camera and effects tests](../scenes/last-train-through-the-mountains/development.md#camera-and-effects-tests) and [five-second study](../scenes/last-train-through-the-mountains/development.md#five-second-study) for earlier passes.

## The Rainforest Suspension Bridge

The [project](../scenes/rainforest-suspension-bridge/README.md) uses Blender 5.2.5 and Cycles CUDA with OptiX denoising. Use an unused base name. The [builder](rainforest-suspension-bridge/build_scene.py) and [renderer](rainforest-suspension-bridge/render.py) refuse to replace existing outputs. Both renders use the saved project at full resolution.

```powershell
$base = 'scenes/rainforest-suspension-bridge/rainforest-suspension-bridge-generated'
$env:BLENDER_SCENE_OUTPUT = "$base.blend"
blender -b --factory-startup --python-exit-code 1 -P scripts/rainforest-suspension-bridge/build_scene.py
Remove-Item Env:BLENDER_SCENE_OUTPUT
blender -b --factory-startup "$base.blend" --python-exit-code 1 -P scripts/rainforest-suspension-bridge/render.py -- "$base.png"
blender -b --factory-startup "$base.blend" --python-exit-code 1 -P scripts/rainforest-suspension-bridge/render.py -- "$base.mp4"
blender -b --factory-startup "$base.blend" --python-exit-code 1 -P scripts/rainforest-suspension-bridge/verify.py -- $base renders/rainforest-suspension-bridge
```

The [verifier](rainforest-suspension-bridge/verify.py) checks the saved frame, animation channels, media dimensions, duration and frame rate. It extracts sample frames to the supplied review directory and compares frame 289 to the PNG. The shared renderer and verifier assume half-resolution movies. This scene uses its own pair to keep the rope mesh legible at 1080p.

## Animated New Year Card

Build the [pop-up harbor](../scenes/animated-new-year-card/README.md) with the [builder](animated-new-year-card/build_scene.py). The [inspection script](animated-new-year-card/inspect.py) checks the greeting, both pairs of sleeves and mittens, the lantern grip and the fireworks. It measures clearance between the cover, mountain layers and waterfront at half-frame intervals during opening and checks that the full clock tower stays in front of both ridges. Preview mode renders eight camera views and three side views in the scene folder.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py animated-new-year-card build
uv run --offline --with "mcp<2" python docker/flight_mcp.py animated-new-year-card preview
.\render.ps1 animated-new-year-card -Format Still
.\render.ps1 animated-new-year-card -Format Video
.\verify.ps1 animated-new-year-card
Get-Content -Raw scripts/animated-new-year-card/check_film.py | wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post - scenes/animated-new-year-card/animated-new-year-card-generated
```

## Animated Christmas Card

Build the [animated paper village](../scenes/animated-christmas-card/README.md) in Docker with Blender 5.2 LTS. The subsequent checks and custom exports use the local Blender CLI. Each export starts from the saved project so the loop can freeze the moving camera independently.

```powershell
$base = 'scenes/animated-christmas-card/animated-christmas-card-generated'
.\build.ps1 animated-christmas-card
blender -b "$base.blend" --python-exit-code 1 -P scripts/animated-christmas-card/verify_folds.py
blender -b "$base.blend" --python-exit-code 1 -P scripts/animated-christmas-card/verify_skaters.py
foreach ($mode in 'still','film','loop','portrait','portrait-loop') {
    blender -b "$base.blend" --python-exit-code 1 -P scripts/animated-christmas-card/render.py -- $base $mode
}
blender -b "$base.blend" --python-exit-code 1 -P scripts/animated-christmas-card/verify.py -- $base
```

The [builder](animated-christmas-card/build_scene.py) runs the [village animation](animated-christmas-card/village.py). The [renderer](animated-christmas-card/render.py) writes the 4K still at frame 697 and eleven additional stills at their saved camera frames. The [verifier](animated-christmas-card/verify.py) checks the greeting timing, personal message emission, both still sizes and all four movies. For resumable landscape and portrait loops, see the [headless Docker commands](../scenes/animated-christmas-card/README.md#render-the-source). The gallery expects published filenames without the generated suffix.

The background build runs the [compositor setup](animated-christmas-card/compositor.py) after the village animation. It appends Film Grain from Blender's bundled assets. The saved project contains the node group locally. The verifier checks the settings and connections for Fog Glow, Bloom and animated Super 8 mm grain. The live MCP preview skips this setup.

With the MCP add-on connected, run `python scripts/animated-christmas-card/show_live.py` from a Python environment with mcp-for-blender installed. This creates a separate scene in the current session and leaves it unsaved. Use `--upgrade` only on the original paper model before adding the village.

The [fold check](animated-christmas-card/verify_folds.py) measures clearance between the moving cover and all 42 mountain and snowcap meshes every half frame during opening. For an open copy with the original frame 224 cover timing, run `python scripts/animated-christmas-card/show_live.py --fix-cover` once to move the final hinge keys to frame 214.

## Cabin in a Snow Globe

- [`build_scene.py`](snow-globe/build_scene.py) builds and saves an editable Blender project.
- [`animate_scene.py`](snow-globe/animate_scene.py) adds the camera orbit and falling snow. The build script runs it automatically.
- [`render_video.py`](snow-globe/render_video.py) renders the animation to MP4. Add `--device CUDA` to use a compatible NVIDIA GPU.
- [`verify_scene.py`](snow-globe/verify_scene.py) checks the camera orbit, snowfall, and loop. It can also validate an MP4 or render three additional views with `--angles <folder>`.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/snow-globe/build_scene.py
blender -b "scenes/snow-globe/snow-globe-cabin-generated.blend" --python-exit-code 1 --python scripts/snow-globe/render_video.py -- "scenes/snow-globe/snow-globe-cabin-generated.mp4"
blender -b "scenes/snow-globe/snow-globe-cabin-generated.blend" --python-exit-code 1 --python scripts/snow-globe/verify_scene.py -- --video "scenes/snow-globe/snow-globe-cabin-generated.mp4"
```

Set `SNOW_GLOBE_OUTPUT` to choose a different Blender file path, or set `SNOW_GLOBE_RENDER=1` to save a still PNG alongside it. Existing outputs are protected from overwrite.

## Matchbox Café

[`build_scene.py`](matchbox-cafe/build_scene.py) builds the matchbox, café furniture, signage, and lighting, then saves an editable Blender project.

```powershell
$env:MATCHBOX_RENDER = '1'
blender -b --factory-startup --python-exit-code 1 --python scripts/matchbox-cafe/build_scene.py
```

The script writes `matchbox-cafe-generated.blend` and, with rendering enabled, `matchbox-cafe-generated.png` in [`scenes/matchbox-cafe/`](../scenes/matchbox-cafe/). Set `MATCHBOX_OUTPUT` to select a different Blender file path.

## 3D Logo Sign

- [`build_scene.py`](logo-sign/build_scene.py) builds the original lettering, brushed-metal housing, neon circuits, and power-on animation.
- [`render_scene.py`](logo-sign/render_scene.py) writes a still PNG or animated MP4. Add `--device CUDA` to use a compatible GPU or `--frame <number>` to render a different still.
- [`verify_scene.py`](logo-sign/verify_scene.py) checks the sequence of the two neon circuits and optionally validates the rendered MP4.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/logo-sign/build_scene.py
blender -b "scenes/logo-sign/blender-mcp-sign-generated.blend" --python-exit-code 1 --python scripts/logo-sign/render_scene.py -- "scenes/logo-sign/blender-mcp-sign-generated.png"
blender -b "scenes/logo-sign/blender-mcp-sign-generated.blend" --python-exit-code 1 --python scripts/logo-sign/render_scene.py -- "scenes/logo-sign/blender-mcp-sign-generated.mp4"
```

Set `LOGO_SIGN_OUTPUT` to choose a different Blender file path.

## Parametric City

[`build_scene.py`](parametric-city/build_scene.py) creates the city modules and the three Geometry Nodes controls. [`verify_scene.py`](parametric-city/verify_scene.py) tests block counts, building height, park coverage, and camera framing.

```powershell
$env:PARAMETRIC_CITY_RENDER = '1'
blender -b --factory-startup --python-exit-code 1 --python scripts/parametric-city/build_scene.py
blender -b "scenes/parametric-city/parametric-city-generated.blend" --python-exit-code 1 --python scripts/parametric-city/verify_scene.py
```

The build writes to [`scenes/parametric-city/`](../scenes/parametric-city/). Set `PARAMETRIC_CITY_OUTPUT` to choose a different Blender file path.

## Marble Run

- [`build_scene.py`](marble-run/build_scene.py) builds the spiral, marble, dominoes, and bell, then animates the seven-second chain reaction.
- [`synthesize_audio.py`](marble-run/synthesize_audio.py) generates rail taps, domino impacts, and bell tones at the animation cue frames. The build script packs the sound into the Blender file.
- [`render_scene.py`](marble-run/render_scene.py) renders a PNG or an MP4 with AAC audio. Add `--device CUDA` to use a compatible GPU.
- [`verify_scene.py`](marble-run/verify_scene.py) checks the animation cues and sound. Add `--video <path>` to check an exported MP4.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/marble-run/build_scene.py
blender -b "scenes/marble-run/marble-run-generated.blend" --python-exit-code 1 --python scripts/marble-run/render_scene.py -- "scenes/marble-run/marble-run-generated.png"
blender -b "scenes/marble-run/marble-run-generated.blend" --python-exit-code 1 --python scripts/marble-run/render_scene.py -- "scenes/marble-run/marble-run-generated.mp4"
```

Set `MARBLE_RUN_OUTPUT` to choose a different Blender file path.

## Room from a Sketch

- [`layout.json`](room-from-sketch/layout.json) defines the room dimensions, openings, and furniture anchors.
- [`draw_floor_plan.py`](room-from-sketch/draw_floor_plan.py) turns the layout into a dimensioned SVG sketch.
- [`build_scene.py`](room-from-sketch/build_scene.py) builds the furnished room with three cameras.
- [`render_scene.py`](room-from-sketch/render_scene.py) renders a PNG from the `cutaway`, `interior`, or `desk` camera.
- [`verify_scene.py`](room-from-sketch/verify_scene.py) checks the model against the plan and optionally checks the generated SVG.

```powershell
python scripts/room-from-sketch/draw_floor_plan.py
blender -b --factory-startup --python-exit-code 1 --python scripts/room-from-sketch/build_scene.py
blender -b "scenes/room-from-sketch/reading-room-generated.blend" --python-exit-code 1 --python scripts/room-from-sketch/render_scene.py -- "scenes/room-from-sketch/reading-room-generated-interior.png" --view interior
```

Set `ROOM_SKETCH_OUTPUT` to choose a different Blender file path.

## Santa's Emergency Landing

- [`build_scene.py`](santas-emergency-landing/build_scene.py) builds the snowy diorama, its characters, and the six-second sleigh release animation.
- [`render_scene.py`](santas-emergency-landing/render_scene.py) writes a PNG or MP4. Add `--device CUDA` to use a compatible GPU, or `--frame <number>` to pick a different still.
- [`verify_scene.py`](santas-emergency-landing/verify_scene.py) checks the release timing, sleigh displacement, and optional video.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/santas-emergency-landing/build_scene.py
blender -b "scenes/santas-emergency-landing/santas-emergency-landing-generated.blend" --python-exit-code 1 --python scripts/santas-emergency-landing/render_scene.py -- "scenes/santas-emergency-landing/santas-emergency-landing-generated.png"
blender -b "scenes/santas-emergency-landing/santas-emergency-landing-generated.blend" --python-exit-code 1 --python scripts/santas-emergency-landing/render_scene.py -- "scenes/santas-emergency-landing/santas-emergency-landing-generated.mp4"
```

Set `SANTA_LANDING_OUTPUT` to choose a different Blender file path.

## The Last Bus Stop

[`build_scene.py`](the-last-bus-stop/build_scene.py) builds the snowy roadside diorama. Set `BUS_STOP_RENDER=1` to render a PNG alongside the Blender project. Set `BUS_STOP_OUTPUT` to choose a different Blender file path.

```powershell
$env:BUS_STOP_RENDER = '1'
blender -b --factory-startup --python-exit-code 1 --python scripts/the-last-bus-stop/build_scene.py
```

Set `BUS_STOP_ANIMATE=1` before building to add the bus with [animate_scene.py](the-last-bus-stop/animate_scene.py). Run [render_scene.py](the-last-bus-stop/render_scene.py) on the animated project and pass an MP4 path after `--`. The [verification script](the-last-bus-stop/verify_scene.py) checks the headlights, approach, stop, and optional MP4.

## A Winter Morning Through the Kitchen Window

[`build_scene.py`](winter-kitchen-window/build_scene.py) builds the room and snowy garden and animates the camera’s focus distance. [`render_scene.py`](winter-kitchen-window/render_scene.py) renders the cup and neighbor focus frames.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/winter-kitchen-window/build_scene.py
blender -b "scenes/winter-kitchen-window/winter-kitchen-window-generated.blend" --python-exit-code 1 --python scripts/winter-kitchen-window/render_scene.py -- "scenes/winter-kitchen-window/rebuild"
```

Set `WINTER_WINDOW_OUTPUT` to choose a different Blender file path.

## The Gnomes Decorate the Forest

- [`build_scene.py`](gnomes-decorate-the-forest/build_scene.py) creates the clearing, gnomes, sled, light string, and five-second tree-lighting animation.
- [`render_scene.py`](gnomes-decorate-the-forest/render_scene.py) writes a PNG or MP4. Add `--device CUDA` to render with a compatible GPU or `--frame <number>` to choose a different still.
- [`verify_scene.py`](gnomes-decorate-the-forest/verify_scene.py) checks that the star is in place before the lights turn on. It also accepts the path to an exported MP4.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/gnomes-decorate-the-forest/build_scene.py
blender -b "scenes/gnomes-decorate-the-forest/gnomes-decorate-the-forest-generated.blend" --python-exit-code 1 --python scripts/gnomes-decorate-the-forest/render_scene.py -- "scenes/gnomes-decorate-the-forest/gnomes-decorate-the-forest-generated.mp4"
```

Set `GNOME_FOREST_OUTPUT` to choose a different Blender file path.

## The Christmas Market After Closing

- [`build_scene.py`](christmas-market-after-closing/build_scene.py) creates the shuttered stalls, bowed strings of lights, sculpted boot prints, and the camera move toward the red mitten.
- [`render_scene.py`](christmas-market-after-closing/render_scene.py) renders a still PNG or an MP4. Add `--device CUDA` to render with a compatible GPU, or `--frame <number>` to choose another still.
- [`verify_scene.py`](christmas-market-after-closing/verify_scene.py) checks the boot trail, the camera’s final framing, and optionally the exported MP4.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/christmas-market-after-closing/build_scene.py
blender -b "scenes/christmas-market-after-closing/christmas-market-after-closing-generated.blend" --python-exit-code 1 --python scripts/christmas-market-after-closing/render_scene.py -- "scenes/christmas-market-after-closing/christmas-market-after-closing-generated.mp4"
```

Set `CHRISTMAS_MARKET_OUTPUT` to choose a different Blender file path.

## Christmas Mail in a Snowstorm

- [`build_scene.py`](christmas-mail-in-a-snowstorm/build_scene.py) builds the winter diorama and animates the wind, envelope, gnome, and snow filling the ski tracks.
- [`render_scene.py`](christmas-mail-in-a-snowstorm/render_scene.py) renders a still PNG or MP4. Add `--device CUDA` to use a compatible GPU or `--frame <number>` to choose another still.
- [`verify_scene.py`](christmas-mail-in-a-snowstorm/verify_scene.py) checks the gust, catch, envelope delivery, and optional MP4.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/christmas-mail-in-a-snowstorm/build_scene.py
blender -b "scenes/christmas-mail-in-a-snowstorm/christmas-mail-in-a-snowstorm-generated.blend" --python-exit-code 1 --python scripts/christmas-mail-in-a-snowstorm/render_scene.py -- "scenes/christmas-mail-in-a-snowstorm/christmas-mail-in-a-snowstorm-generated.mp4"
```

Set `CHRISTMAS_MAIL_OUTPUT` to choose a different Blender file path.

## The Barn Gnome and the Bowl of Porridge

- [`build_scene.py`](barn-gnome-and-porridge/build_scene.py) builds the barn doorway, steaming bowl, paw prints, and the cat’s climb up three steps.
- [`render_scene.py`](barn-gnome-and-porridge/render_scene.py) renders a PNG or MP4. Add `--device CUDA` to use a compatible GPU or `--frame <number>` to choose another still.
- [`verify_scene.py`](barn-gnome-and-porridge/verify_scene.py) checks the paw prints, gnome’s glance, cat’s climb, and optional MP4.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/barn-gnome-and-porridge/build_scene.py
blender -b "scenes/barn-gnome-and-porridge/barn-gnome-and-porridge-generated.blend" --python-exit-code 1 --python scripts/barn-gnome-and-porridge/render_scene.py -- "scenes/barn-gnome-and-porridge/barn-gnome-and-porridge-generated.mp4"
```

Set `BARN_GNOME_OUTPUT` to choose a different Blender file path.

## Final seven winter scenes

| Scene | Build script |
| --- | --- |
| Orange and Cloves | [`build_scene.py`](orange-and-cloves/build_scene.py) |
| A Frozen Pond at Blue Hour | [`build_scene.py`](frozen-pond-blue-hour/build_scene.py) |
| Polar Night at the Quay | [`build_scene.py`](polar-night-at-the-quay/build_scene.py) |
| New Year's Eve from an Attic Window | [`build_scene.py`](new-years-eve-attic-window/build_scene.py) |
| A Christmas Bauble on the Mountain Plateau | [`build_scene.py`](christmas-bauble-mountain-plateau/build_scene.py) |
| The Christmas Tree on the Frozen Lake | [`build_scene.py`](christmas-tree-frozen-lake/build_scene.py) |
| The Gnome's Christmas Workshop Beneath the Snow | [`build_scene.py`](gnomes-christmas-workshop-beneath-snow/build_scene.py) |

These scripts use [shared scene primitives](scene_tools.py) and save a separate `-generated.blend` file by default. Set `BLENDER_SCENE_OUTPUT` to choose a new Blender file path. The scripts require only Blender and the files in this repository.

Run these commands from the repository root. Change the scene folder and filename to render a different project. Omit the video command and the MP4 argument to verify a still-only scene.

```powershell
$scene = 'frozen-pond-blue-hour'
$built = "scenes/$scene/$scene-generated"
blender -b --factory-startup --python-exit-code 1 --python "scripts/$scene/build_scene.py"
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.png"
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.mp4" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/verify_scene.py -- "$built.png" "$built.mp4"
```

The [shared renderer](render_scene.py) supports `--frame <number>` for PNGs. It uses the CPU by default. The [verification script](verify_scene.py) checks the camera, image dimensions, and the MP4's frame count, resolution, and frame rate.

## Kelp Forest at Low Tide

The [build script](kelp-forest-at-low-tide/build_scene.py) generates the seabed, kelp blade meshes and shape keys, drifting caustic patterns, and the fish's swim path. It uses Blender's built-in shaders and mesh tools.

```powershell
$built = 'scenes/kelp-forest-at-low-tide/kelp-forest-at-low-tide-generated'
blender -b --factory-startup --python-exit-code 1 --python scripts/kelp-forest-at-low-tide/build_scene.py
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.png" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.mp4" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/verify_scene.py -- "$built.png" "$built.mp4"
```

Set `BLENDER_SCENE_OUTPUT` to choose a different new `.blend` file. Omit `--device CUDA` to render on the CPU.

## The Watchmaker's Bench

The [build script](the-watchmakers-bench/build_scene.py) creates the machined case and its hinged lid, the toothed wheels and ruby bearings, and the loose tools on the bench. It uses Blender meshes and procedural materials.

```powershell
$built = 'scenes/the-watchmakers-bench/the-watchmakers-bench-generated'
blender -b --factory-startup --python-exit-code 1 --python scripts/the-watchmakers-bench/build_scene.py
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.png" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/verify_scene.py -- "$built.png"
```

Set `BLENDER_SCENE_OUTPUT` to choose a different new `.blend` file. Omit `--device CUDA` to render on the CPU.

## Lighthouse in Sea Fog

The [build script](lighthouse-in-sea-fog/build_scene.py) generates the basalt headland, lighthouse, bell buoy, and fog. It animates the spotlight's rotation, the sea swells, and the buoy's own motion over five seconds.

```powershell
$built = 'scenes/lighthouse-in-sea-fog/lighthouse-in-sea-fog-generated'
blender -b --factory-startup --python-exit-code 1 --python scripts/lighthouse-in-sea-fog/build_scene.py
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.png" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.mp4" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/verify_scene.py -- "$built.png" "$built.mp4"
```

Set `BLENDER_SCENE_OUTPUT` to choose a different new `.blend` file. Omit `--device CUDA` to render on the CPU.

## Coastal, workshop, and still-life scenes

| Scene | Build script |
| --- | --- |
| A Paper Fjord in an Open Book | [`build_scene.py`](paper-fjord-in-an-open-book/build_scene.py) |
| Rain on the Tram Table | [`build_scene.py`](rain-on-the-tram-table/build_scene.py) |
| A Greenhouse After the Rain | [`build_scene.py`](greenhouse-after-the-rain/build_scene.py) |
| An Old Mill Under the Floorboards | [`build_scene.py`](old-mill-under-the-floorboards/build_scene.py) |
| A Printshop in Two Colors | [`build_scene.py`](printshop-in-two-colors/build_scene.py) |
| A Weather Station Above the Clouds | [`build_scene.py`](weather-station-above-the-clouds/build_scene.py) |
| A Dropped Pomegranate | [`build_scene.py`](dropped-pomegranate/build_scene.py) |

Run the following commands from the repository root. Change the scene folder and filename for another project. For the greenhouse and pomegranate stills, skip the video command and omit the MP4 from verification.

```powershell
$scene = 'paper-fjord-in-an-open-book'
$built = "scenes/$scene/$scene-generated"
blender -b --factory-startup --python-exit-code 1 --python "scripts/$scene/build_scene.py"
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.png" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.mp4" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/verify_scene.py -- "$built.png" "$built.mp4"
```

Set `BLENDER_SCENE_OUTPUT` to choose a fresh Blender file path. Omit `--device CUDA` to render on the CPU.

## Winter Rally on the Living Room Floor

[`build_scene.py`](winter-rally/build_scene.py) builds both cars, the track and the winter scenery. The `path` function defines the lanes and banking. Edit `distance` to adjust race timing. Timing cues use the original 24 fps scale. The builder samples the motion at 48 fps and converts cues to timeline frames with `tick`. The camera cuts are marked on the timeline. Frame 205 is the still.

```powershell
$built = 'scenes/winter-rally/winter-rally-generated'
blender -b --factory-startup --python-exit-code 1 --python scripts/winter-rally/build_scene.py
blender -b "$built.blend" --python-exit-code 1 --python scripts/winter-rally/check_race.py
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.png" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/render_scene.py -- "$built.mp4" --device CUDA
blender -b "$built.blend" --python-exit-code 1 --python scripts/verify_scene.py -- "$built.png" "$built.mp4"
```

[`check_race.py`](winter-rally/check_race.py) checks framing and all eight wheels against the distance traveled each frame. It also checks camera height, the half-car lead, the start, the lead change and flag movement. For a different output name, change `$built` and set `$env:BLENDER_SCENE_OUTPUT = "$built.blend"` before building. Choose unused paths. Omit `--device CUDA` for CPU rendering.

## The Bookshelf to Harbour Rally

The [scene](../scenes/bookshelf-to-harbour-rally/README.md) uses the Blender 5.2 Docker workflow. Run these commands from the repository root with fresh generated paths.

```powershell
.\build.ps1 bookshelf-to-harbour-rally
.\render.ps1 bookshelf-to-harbour-rally -Format Still
.\render.ps1 bookshelf-to-harbour-rally -Format Video
.\verify.ps1 bookshelf-to-harbour-rally
```

[Build entry point](bookshelf-to-harbour-rally/build_scene.py) · [Track and gates](bookshelf-to-harbour-rally/course.py) · [Cars](bookshelf-to-harbour-rally/cars.py) · [Harbour](bookshelf-to-harbour-rally/harbour.py) · [Materials](bookshelf-to-harbour-rally/kit.py)

Edit station curves and finish timing in [race.py](bookshelf-to-harbour-rally/race.py). One unit represents 35 mm. [Motion and cameras](bookshelf-to-harbour-rally/motion.py) bake the curves into editable keys. Frame 1,501 is the still. For small CUDA previews, run Blender on the saved project with `-P scripts/bookshelf-to-harbour-rally/preview.py -- <output-directory> 1501 1831`.

Verification runs [check_race.py](bookshelf-to-harbour-rally/check_race.py) before the shared media checks. It checks camera markers, car positions and clearances, wheel travel, the gate, the bridge crossing, the six finish times and the bell.

## Compact Home 70

Run the [furnished house](../scenes/compact-home/README.md) [builder](compact-home/build_scene.py) in Docker with Blender 5.2 LTS. The subsequent checks and view exports use the local Blender CLI.

```powershell
$built = 'scenes/compact-home/compact-home-generated'
.\build.ps1 compact-home
blender -b "$built.blend" --python-exit-code 1 -P scripts/compact-home/verify_climate.py
blender -b "$built.blend" --python-exit-code 1 -P scripts/compact-home/verify_finishes.py
blender -b "$built.blend" --python-exit-code 1 -P scripts/compact-home/verify_fan.py
blender -b "$built.blend" --python-exit-code 1 -P scripts/compact-home/verify_village.py
foreach ($view in 'exterior','cutaway','plan','deck','kitchen','dining','lounge','bath','steps','porch','sofa','media','table','stove','art','main','wardrobe','single','guest','hall','passage','laundry','vanity') {
    $env:HOME_VIEW = $view
    $image = if ($view -eq 'cutaway') { "$built.png" } else { "$built-$view.png" }
    blender -b "$built.blend" --python-exit-code 1 -P scripts/compact-home/select_view.py -P scripts/render_scene.py -- $image
    blender -b "$built.blend" --python-exit-code 1 -P scripts/compact-home/select_view.py -P scripts/verify_scene.py -- $image
}
```

The [view selector](compact-home/select_view.py) prepares the selected camera and collection visibility on each fresh load. For the live version, use Python with mcp-for-blender installed and run `python scripts/compact-home/show_live.py` with the Blender MCP add-on connected. The [live script](compact-home/show_live.py) expects a scene named Scene containing only Camera and Light. It adds the house to that scene, switches the camera and world, and disables the original light for rendering. It leaves the session unsaved. Use `--terrace-only` to add the garden, terrace and exterior to the earlier living-room entrance model once. To add only the canopy to an existing uncovered terrace, run `python scripts/compact-home/show_live.py --roof-only`.

The [plan script](compact-home/draw_plan.py) redraws the [dimensioned sketch](../scenes/compact-home/compact-home-70m2.png) from the repository root with Pillow and Windows Arial fonts. The [one-time entry edit](compact-home/move_entry.py) records the MCP changes to the original layout. The [bathroom edit](compact-home/swap_bath.py) records the one-time swap of the vanity and washer in the open scene. The [shower edit](compact-home/swap_shower.py) then exchanges the shower and washer. For the previous house with the bathroom window on the rear wall, use `python scripts/compact-home/show_live.py --climate-only` once. This replaces the rear and right wall runs and their cladding, moves the window over the toilet and adds three indoor units. Use `--check-climate` to run the [placement checks](compact-home/verify_climate.py) over MCP. For the house with AC units on the original walls, use `--finish-only` once to reposition the indoor units, add the kitchen window, open curtains and railing. Run `--check-finishes` to verify the result in Blender.

For the house with transparent terrace panels and no ceiling fan, run `python scripts/compact-home/show_live.py --fan-only` once. This fits solid panels and a dining fan, checks both changes and preserves the active camera. New builds include these changes. The dining view has its own camera.

For the house with the dining fan and original two-step stair, run `python scripts/compact-home/show_live.py --village-only` once. The [extension](compact-home/village.py) lowers the garden relative to the floor datum, adds the raised entrance, trellis, village setting, extractor, decor and 18 cameras. It keeps the active camera and leaves the scene unsaved. The [checks](compact-home/verify_village.py) cover stair levels, deck height, kitchen changes, trellis and camera count. The [tour](../scenes/compact-home/tour.html) uses the published PNG names. The selector sets 16 samples for the nine large images and 10 for the 14 additional views.

For a village house with a tiled wall or two short kitchen windows, run `python scripts/compact-home/show_live.py --windows-only` once. The [kitchen script](compact-home/kitchen_windows.py) fits three 36 × 117 cm windows to match the sink opening, replaces the shelves with a framed landscape and preserves the existing camera. The background check tests each opening from both sides and checks the artwork position against the cabinet door width. Use `stove` for the windows and `art` for the opposite wall.

For a house with the updated kitchen without the terrace sofa camera, run `python scripts/compact-home/show_live.py --sofa-only` once to add `Tour | sofa` without changing the active camera.
