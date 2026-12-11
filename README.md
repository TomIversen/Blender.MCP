# Blender.MCP

Blender.MCP is a collection of small, reproducible 3D scenes developed with Blender and Model Context Protocol (MCP). MCP connects an assistant to a running Blender session for interactive scene creation and inspection. The Python scripts use Blender’s built-in API and can also run directly in Blender.

The first finished scene is **Cabin in a Snow Globe**. A warmly lit cabin sits among snow-covered spruce trees while snow falls and the camera makes an eight-second orbit.

- [Editable Blender project](scenes/snow-globe/snow-globe-cabin.blend)
- [Still render](scenes/snow-globe/snow-globe-cabin.png)
- [Animation](scenes/snow-globe/snow-globe-cabin.mp4)

**Matchbox Café** is a miniature coffee shop built inside an open matchbox drawer, with a tiled counter, bistro seating, and a glowing matchstick streetlamp. See the [Blender project](scenes/matchbox-cafe/matchbox-cafe.blend) and [still render](scenes/matchbox-cafe/matchbox-cafe.png).

**3D Logo Sign** turns the repository name into an original cyan-and-amber neon sign on a brushed-metal housing. See the [Blender project](scenes/logo-sign/blender-mcp-sign.blend), [still render](scenes/logo-sign/blender-mcp-sign.png), and [power-on animation](scenes/logo-sign/blender-mcp-sign.mp4).

**Parametric City** is a miniature urban model with three Geometry Nodes controls for grid size, building height, and park coverage. See the [scene guide](scenes/parametric-city/README.md), [Blender project](scenes/parametric-city/parametric-city.blend), and [still render](scenes/parametric-city/parametric-city.png).

**Marble Run** follows a striped marble down a spiral and through a 13-domino chain reaction that rings a brass bell. See the [scene guide](scenes/marble-run/README.md), [Blender project](scenes/marble-run/marble-run.blend), and [animation with sound](scenes/marble-run/marble-run.mp4).

**Room from a Sketch** turns a dimensioned floor plan into a furnished reading room with three camera views. See the [scene guide](scenes/room-from-sketch/README.md), [floor plan](scenes/room-from-sketch/floor-plan.svg), and [Blender project](scenes/room-from-sketch/reading-room.blend).

**Santa's Emergency Landing** is a snowbank diorama where Santa's stranded sleigh breaks loose while a reindeer sits on a present. See the [scene guide](scenes/santas-emergency-landing/README.md), [Blender project](scenes/santas-emergency-landing/santas-emergency-landing.blend), and [animation](scenes/santas-emergency-landing/santas-emergency-landing.mp4).

## Repository layout

- [`scenes/`](scenes/) holds Blender projects, renders, and videos, one folder per scene.
- [`scripts/`](scripts/) holds the matching build, animation, render, and verification scripts.
- [`ROADMAP.md`](ROADMAP.md) tracks finished and planned scenes.

Use Blender 5.2 to reproduce the scenes. See the [script instructions](scripts/README.md) for build and render commands.
