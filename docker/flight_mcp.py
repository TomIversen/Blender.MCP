"""Local MCP client and stdio server for headless Blender builds."""
import argparse
import asyncio
import os
import subprocess
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parents[1]
SCENES = ["nostromo-night-shift","endurance-ice-moon","discovery-one","serenity-desert-outpost","animated-new-year-card","ember-dragon","cinder-dragon","gale-dragon","the-viking-longhouse","the-dragons-egg","dragon-phone-stand"]
server = FastMCP("Blender Docker flights")

def run(args):
    result = subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stdout[-2400:])
    return result.stdout

@server.tool()
def build_scene(scene: str) -> str:
    """Build one supported scene with the repository's Blender Docker wrapper."""
    if scene not in SCENES:
        raise ValueError(scene)
    return run(["pwsh", "-NoProfile", "-File", "./build.ps1", scene])

@server.tool()
def inspect_scene(scene: str, preview: bool = False) -> str:
    """Reopen a generated Blender project in Docker and inspect its geometry or animation."""
    if scene not in SCENES:
        raise ValueError(scene)
    return run(["wsl.exe", "-d", "Ubuntu-24.04", "--", "docker", "compose", "run",
                "--rm", "-T", "gpu" if preview else "blender",
                f"scenes/{scene}/{scene}-generated.blend", "--python",
                f"scripts/{scene}/inspect.py" if scene in ("animated-new-year-card","ember-dragon","cinder-dragon","gale-dragon","the-viking-longhouse","the-dragons-egg","dragon-phone-stand")
                else "scripts/inspect_flight.py", "--", "preview" if preview else "check"])

async def client(slug, mode):
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).resolve()), "server"],
        env={"OS": os.environ.get("OS", os.name)},
    )
    async with stdio_client(params) as (reader,writer):
        async with ClientSession(reader,writer) as session:
            await session.initialize()
            calls = [("inspect_scene", {"scene":slug,"preview":mode=="preview"})]
            if mode=="build":
                calls.insert(0,("build_scene",{"scene":slug}))
            for name,args in calls:
                response = await session.call_tool(name,args)
                print(response.content[0].text,flush=True)
                if response.isError:
                    return 1
    return 0

if __name__ == "__main__":
    if sys.argv[1:] == ["server"]:
        server.run(transport="stdio")
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("scene", choices=SCENES)
        parser.add_argument("mode", choices=["build", "check", "preview"])
        args = parser.parse_args()
        sys.exit(asyncio.run(client(args.scene, args.mode)))
