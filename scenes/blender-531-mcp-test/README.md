# Blender 5.3.1 MCP Test

A brass cube floats above a labeled pedestal. The test created the scene in a live Blender 5.3.1 session through MCP, moved the cube from Z 1.04 to Z 1.36, and read back its final position through a separate MCP call. Add-on 2.3 reported protocol 19.

<img src="blender-531-mcp-test.png" alt="An amber cube hovers above a blue pedestal labeled MCP 5.3.1" width="320">

[Blender project](blender-531-mcp-test.blend) · [Still render](blender-531-mcp-test.png) · [Build script](../../scripts/blender-531-mcp-test/build_scene.py) · [Live MCP test script](../../scripts/blender-531-mcp-test/verify_live_mcp.py)

For a fresh live test, start the Blender MCP server in Blender 5.3.1 and run the test script with the Python environment that has `mcp-for-blender` installed. The script creates a separate scene and stops if that scene already exists.

The standalone project was built from the same script in Blender 5.3.1 in background mode. Building and saving it took 0.6 seconds, and the 960 × 720 EEVEE still took 5.6 seconds. Design and scripting time was untracked.
