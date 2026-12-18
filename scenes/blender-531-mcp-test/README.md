# Blender 5.3.1 MCP Test

A brass cube floats above a labeled pedestal. The test created the scene in a live Blender 5.3.1 session through MCP, moved the cube from Z 1.04 to Z 1.36, and read back its final position through a separate MCP call. Add-on 2.3 reported protocol 19.

<img src="blender-531-mcp-test.png" alt="An amber cube hovers above a blue pedestal labeled MCP 5.3.1" width="320">

[Blender project](blender-531-mcp-test.blend) · [Still render](blender-531-mcp-test.png) · [Build script](../../scripts/blender-531-mcp-test/build_scene.py) · [Live MCP test script](../../scripts/blender-531-mcp-test/verify_live_mcp.py)

For a fresh live test, start the Blender MCP server in Blender 5.3.1 and run the test script with the Python environment that has `mcp-for-blender` installed. The script creates a separate scene and stops if that scene already exists.

The standalone project was built from the same script in Blender 5.3.1 in background mode. Building and saving it took 0.6 seconds, and the 960 × 720 EEVEE still took 5.6 seconds. Design and scripting time was untracked.

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 blender-531-mcp-test
```

Blender saves `scenes/blender-531-mcp-test/blender-531-mcp-test-generated.blend`. Move any previous `-generated` outputs before rebuilding. The live MCP connection test runs separately in desktop Blender.

## Render the source

Use the local Blender CLI with EEVEE for this still. Skip this step if you already have `scenes/blender-531-mcp-test/blender-531-mcp-test-generated.png`.

```powershell
blender -b scenes/blender-531-mcp-test/blender-531-mcp-test-generated.blend --python-exit-code 1 -P scripts/render_scene.py -- scenes/blender-531-mcp-test/blender-531-mcp-test-generated.png
```

## Post-processing

From the repository root, use [FFmpeg in Docker](../../docker/README.md#png-sequences-and-post-processing) to increase contrast and saturation slightly. The `-n` flag protects existing exports.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint ffmpeg post -n -i scenes/blender-531-mcp-test/blender-531-mcp-test-generated.png -vf "eq=contrast=1.04:saturation=1.05" -vframes 1 -update 1 renders/blender-531-mcp-test-graded.png
```

The result is `renders/blender-531-mcp-test-graded.png`. To skip building and rendering, use `scenes/blender-531-mcp-test/blender-531-mcp-test.png` as the input after `-i`.
