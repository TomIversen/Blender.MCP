# 3D Logo Sign

An original **BLENDER.MCP** wordmark made from cyan and amber neon tubes mounted in brushed-aluminum channels. The sign sits in a dark enamel housing with recessed fasteners. Over four seconds, the two lighting circuits flicker on in sequence and settle at full power.

<img src="blender-mcp-sign.png" alt="The BLENDER.MCP sign lit in cyan and amber neon" width="320">

[Blender project](blender-mcp-sign.blend) · [Still render](blender-mcp-sign.png) · [Power-on animation](blender-mcp-sign.mp4)

The scene was built via MCP. The [build script](../../scripts/logo-sign/build_scene.py) creates the sign and animation. The [script guide](../../scripts/README.md#3d-logo-sign) covers building, rendering, and verification.

| Step | Measured time |
| --- | --- |
| Build and save the Blender file | About 0.8 s |
| Render the still at 1200 × 800 | About 13 s |
| Render the 96-frame MP4 at 600 × 400 | About 1 min 22 s |

Times were measured in Blender 5.2.3. The build includes startup and save. The video was rendered in Cycles with CUDA. Design, scripting, and iteration time was not tracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 logo-sign
```

Blender saves `scenes/logo-sign/blender-mcp-sign-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

CUDA is the default. Append `-Device CPU` to render on the CPU. Skip this step if you already have `scenes/logo-sign/blender-mcp-sign-generated.mp4`.

```powershell
.\render.ps1 logo-sign -Format Video
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `Cinematic` profile for extra contrast and a light vignette. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 logo-sign -Source Generated -Profile Cinematic
```

The result is `renders/logo-sign/blender-mcp-sign-generated-cinematic.mp4`. To grade an existing `scenes/logo-sign/blender-mcp-sign.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
