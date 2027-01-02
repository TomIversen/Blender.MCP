# Serpent Guards

[Blender project](serpent-guards.blend) · [Temple still](serpent-guards.png) · [STL preview](serpent-guards-prints.png) · [Brief](brief.md) · [Scripts](../../scripts/serpent-guards/)

<img src="serpent-guards.png" alt="Five cobra-helmeted guards in gold and steel armour stand in formation between temple braziers" width="320">
<img src="serpent-guards-prints.png" alt="The five reimported single-colour STL models on oval plinths" width="320">

A stylised static tribute to Stargate SG-1. The [television helmet](https://www.icollector.com/Lot-1376-STARGATE-SG-1-1997-2007-Light-Up-Jaffa-Serpent-Guard-Helmet_i49236594) informed the flared hood and illuminated eyes. Each figure has a named collection and a matching parent empty. The temple, lights and camera are separate. The leader holds a diagonal staff in both hands.

## Individual figures

| Position as seen from the camera | Binary STL | Width × depth × height in mm |
| --- | --- | --- |
| Far left | [West sentry](west-sentry.stl) | 80.11 × 55.15 × 150 |
| Inner left | [West guard](west-guard.stl) | 80.18 × 55.20 × 150 |
| Centre | [First Prime](first-prime.stl) | 80.28 × 55.26 × 150 |
| Inner right | [East guard](east-guard.stl) | 80.18 × 55.20 × 150 |
| Far right | [East sentry](east-sentry.stl) | 80.11 × 55.15 × 150 |

Print upright at 100% in millimetres, flat base down. Each staff joins the hand and the plinth. For a first FDM trial, start with 0.16–0.20 mm layers, three walls and 12–15% infill. Preview tree supports around the chin, forearms, hands, staff tips and lower apron. Check the diagonal shaft on the leader in particular. Remove supports carefully around the staff. These figures have not been physically test printed.

The [exporter](../../scripts/serpent-guards/print_models.py) combines the evaluated meshes, adds the plinth and remeshes each figure. It checks both the result and the reimported STL. All five passed the single-shell, manifold, winding, self-intersection, height and flat-footprint checks. The single-colour preview uses the exported STL files.

## Build with Docker

Follow the [Docker setup](../../docker/README.md#install-or-rebuild-the-image). Run from the repository root with Blender 5.2.6 LTS. Save any edits and move prior generated files aside before rebuilding.

```powershell
.\build.ps1 serpent-guards
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T blender scenes/serpent-guards/serpent-guards-generated.blend -P scripts/serpent-guards/print_models.py -- all
```

The first command creates `scenes/serpent-guards/serpent-guards-generated.blend`. The second writes five `*-generated.stl` files beside it. Replace `all` with a single name such as `first-prime` to export one guard. Check the published STLs without rebuilding with the following command.

```powershell
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T blender scenes/serpent-guards/serpent-guards.blend -P scripts/serpent-guards/print_models.py -- check
```

## Render the source

```powershell
.\render.ps1 serpent-guards -Format Still
.\verify.ps1 serpent-guards -Format Still
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T gpu scenes/serpent-guards/serpent-guards-generated.blend -P scripts/serpent-guards/print_models.py -- preview
```

The first two commands render and verify `serpent-guards-generated.png`. The last command reads the generated STLs and saves `serpent-guards-generated-prints.png` alongside the project.

Building and saving took 1.35 s in Blender. Export and validation took 66.96 s for five figures. The final 2560 × 1440 Cycles CUDA image took 25.90 s including Docker startup. The 2400 × 1180 STL preview took 26.38 s from Blender startup. Design and scripting time were untracked.

## Post-processing

Make a smaller copy of the published still without rebuilding. The output is `renders/serpent-guards/small.png`.

```powershell
wsl.exe -d Ubuntu-24.04 --exec docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/serpent-guards/serpent-guards.png -vf scale=1280:720 -frames:v 1 renders/serpent-guards/small.png
```
