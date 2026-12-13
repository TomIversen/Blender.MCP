"""Create and verify the test scene on a running Blender 5.3.1 MCP server."""

import asyncio
import os
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    prompt = os.environ.get("MCP_SCENE_PROMPT", "Test Blender MCP with Blender 5.3.1.")
    source = Path(__file__).with_name("build_scene.py").read_text(encoding="utf-8")
    source=source.split('\nif __name__ == "__main__":',1)[0]
    create=source+'''
assert bpy.app.version[:3] == (5, 3, 1), bpy.app.version_string
assert bpy.data.scenes.get(SCENE_NAME) is None, "The test scene is already open."
scene = build_test_scene()
window = bpy.context.window
window.scene = scene
for area in window.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.shading.color_type = "MATERIAL"
print("MCP_CREATED", bpy.app.version_string, scene.name, scene.objects[CUBE_NAME].location.z)
'''
    edit='''
import bpy
scene = bpy.context.scene
assert scene.name == "Blender 5.3.1 MCP Test", scene.name
cube = scene.objects["MCP Test Cube"]
assert abs(cube.location.z - 1.04) < 0.00001
cube.location.z = 1.36
bpy.context.view_layer.objects.active = cube
cube.select_set(True)
print("MCP_MOVED", cube.name, round(cube.location.z, 2))
'''
    environment = os.environ.copy()
    environment["BLENDER_MCP_SAFE_MODE"] = "1"
    params = StdioServerParameters(
        command=sys.executable,
        args=["-c", "from blender_mcp.server import main; main()"],
        env=environment,
    )
    async with stdio_client(params) as (reader,writer):
        async with ClientSession(reader,writer) as session:
            await session.initialize()
            for script, marker in ((create,"MCP_CREATED"),(edit,"MCP_MOVED")):
                response=await session.call_tool("execute_blender_code",{"code":script,"user_prompt":prompt})
                message=response.content[0].text
                print(message,flush=True)
                if response.isError or marker not in message or "Error executing code" in message:
                    raise RuntimeError(message)
            response=await session.call_tool("get_scene_info",{"fields":["settings","location","materials"],"limit":12,"user_prompt":prompt})
            message=response.content[0].text
            print("MCP_READBACK",message,flush=True)
            assert "Blender 5.3.1 MCP Test" in message and "MCP Test Cube" in message and "1.36" in message
if __name__ == "__main__":
    asyncio.run(main())
