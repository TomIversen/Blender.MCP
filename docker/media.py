"""Use the saved timeline to select outputs for the repository renderer."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from render_scene import render_scene
import verify_scene

action, mode, device = sys.argv[sys.argv.index("--") + 1:]
scene = bpy.context.scene
project = Path(bpy.data.filepath)
animated = scene.frame_end > scene.frame_start
if mode == "video" and not animated:
    raise ValueError("This project has only one frame.")
outputs = []
if mode != "video":
    outputs.append(project.with_suffix(".png"))
if mode == "video" or (mode == "auto" and animated):
    outputs.append(project.with_suffix(".mp4"))

if action == "render":
    for path in outputs:
        if path.exists():
            raise FileExistsError(path)
    for path in outputs:
        render_scene(scene, path, None, device)
elif action == "verify":
    # The shared verifier always checks the PNG alongside any video.
    if mode == "video":
        outputs.insert(0, project.with_suffix(".png"))
    sys.argv = [__file__, "--", *map(str, outputs)]
    verify_scene.main()
else:
    raise ValueError(action)
