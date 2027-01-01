# Dragon Phone Stand

[STL](dragon-phone-stand.stl) · [Blender project](dragon-phone-stand.blend) · [With phone](dragon-phone-stand.png) · [Bare stand](dragon-phone-stand-single.png) · [Cable route](dragon-phone-stand-underside.png) · [Brief](brief.md) · [Scripts](../../scripts/dragon-phone-stand/)

<img src="dragon-phone-stand.png" alt="A jade dragon peeks around a charging phone with a mountain landscape on its screen" width="320">
<img src="dragon-phone-stand-single.png" alt="Single-colour print showing the folded wings and the split tail supports" width="320">

Drake holds a phone in portrait orientation at 65° to the desk. The tail curls up on the left and forms a split lip below the display. Only the stand is exported. Hide the fit reference collection to see the painted stand alone.

## Fit and printing

The case measures 84 mm across, 13 mm at the charging port and 15 mm at the camera. The 86 mm opening and 15 mm slot include small allowances for mesh smoothing. The front lip rises 5 mm along the screen. The 26 mm front opening fits the reference plug (13 × 7 × 22 mm).

### Optional hidden cable

Lift the stand and lay the cable into the open groove from below, then set the stand down with the lead exiting at the rear. No plug needs to pass through the groove. The 12 mm base has a smaller rear fillet at the exit. The minimum sampled vertical thickness above the groove is 5.87 mm, excluding the last 2 mm at each open end. The 7 mm wide, 6.3 mm deep channel has sloped shoulders and a short bridge. Check that the slicer leaves the channel clear. A 4 mm lead with a roughly 17.5 mm bend radius cleared the stand by about 0.8 mm in the model. If your cable is stiff or the strain relief is longer, use the open front route instead.

<img src="dragon-phone-stand-underside.png" alt="White charging lead running along the central groove beneath the base" width="320">

The [fit check](../../scripts/dragon-phone-stand/fit.py) samples the mesh against the swept volume of a rectangular phone sliding parallel to the wings. It found no intrusion into the phone, screen, camera or plug envelopes. The dummy assumes a 168 mm case height, a 5 mm screen border and a camera bump covering the upper 60 mm. Check these assumptions and the button positions against the actual case.

A static 1 N push normal to either upper screen corner kept the calculated centre of pressure inside the base for a 249 g phone and a 150 g or 250 g stand. This assumes uniform density and no sliding. Verify actual stability, cable stiffness and access on a test print.

Print upright, flat base down, at 100% in millimetres. Size **167.9 × 124.0 × 140.0 mm**. Both the saved mesh and reimported STL passed the single-shell, manifold, winding and self-intersection checks. No assembly is required. The Fast profile uses a 0.14 mm first layer and 0.25 mm thereafter. Start with three walls and 12–15% infill. Preview with supports off and bridging enabled, especially under the chin at 59–67 mm and at the tail tips. Preview the short bridges across the cable groove and ensure the lines cross the groove width.

The first Fast Mode print finished in **5 h 26 min without supports**. The printer estimated **4 h 42 min 04 s** at startup. The cased iPhone 18 Pro Max fit well with a few millimetres of clearance on each side. The completed print shows an orange dragon on a grey base. The wing tips, horns and rounded chin appear intact in the front view. Cable fit has not yet been confirmed on the physical print.

The [layer check](../../scripts/dragon-phone-stand/layers.py) samples 560 mid-layer sections of the exported STL for the Fast profile on a 0.10 mm grid. It flags pixels without material within two grid steps on each axis in the preceding layer. The widest sampled gap across the cable groove was 2.3 mm at this setting. At flagged points under the muzzle and around the tail the maximum horizontal distance to the preceding section was about 0.30 and 0.32 mm respectively. These are geometric estimates. Fast-mode speeds and cooling were not simulated. Append `-- --uniform` to the layer check command to reproduce the previous 0.20 mm profile (700 sections, 1.5 mm groove span). The mesh had no downward local minima above 0.20 mm. The check estimates overhangs and short spans from the geometry. It cannot predict cooling, extrusion or toolpath direction.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image) and [MCP setup](../../scripts/README.md#docker-mcp-builds). From the repository root with Blender 5.2.6 LTS, run the following command.

```powershell
uv run --offline --with "mcp<2" python docker/flight_mcp.py dragon-phone-stand build
```

MCP invokes `.\build.ps1 dragon-phone-stand`, then [checks and exports](../../scripts/dragon-phone-stand/inspect.py) the saved mesh. Outputs are `scenes/dragon-phone-stand/dragon-phone-stand-generated.blend` and the matching `-generated.stl`. Move generated files together before rebuilding. Adjust the dimensions near the top of the [builder](../../scripts/dragon-phone-stand/build_scene.py) and update the independent fit test if the phone changes.

## Render the source

The first command renders the saved project to the matching `-generated.png`. The second renders the reimported STL to `-generated-single.png` in the same directory and shows the cable in the saved stand as `-generated-underside.png`.

```powershell
.\render.ps1 dragon-phone-stand -Format Still
uv run --offline --with "mcp<2" python docker/flight_mcp.py dragon-phone-stand preview
.\verify.ps1 dragon-phone-stand -Format Still
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/dragon-phone-stand/dragon-phone-stand-generated.blend -P scripts/dragon-phone-stand/fit.py
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/dragon-phone-stand/dragon-phone-stand-generated.blend -P scripts/dragon-phone-stand/layers.py
```

Build and save took 7.96 s in Blender. The 1600 × 1600 CUDA stills took 7.05 s with the phone and 7.24 s with the imported STL from Blender startup to saving. The underside took another 2.17 s. Design and scripting time were untracked.

## Post-processing

Export a smaller still from the published image without rebuilding.

```powershell
New-Item -ItemType Directory -Force renders/dragon-phone-stand
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/dragon-phone-stand/dragon-phone-stand.png -vf scale=800:800 -vframes 1 renders/dragon-phone-stand/small.png
```
