"""Check the reopened build before a renderer can override its device."""
import bpy


for scene in bpy.data.scenes:
    if scene.render.engine == "CYCLES" and scene.cycles.device != "GPU":
        raise RuntimeError(
            f"{bpy.data.filepath}: {scene.name!r} uses Cycles with {scene.cycles.device}. "
            "Set scene.cycles.device = 'GPU' in the builder before saving."
        )
