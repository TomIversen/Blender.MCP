"""Render the saved paint from the front and the raised inspection angle."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_scene import render_scene
s=bpy.context.scene
assert s.cycles.device=="GPU"
base=Path(bpy.data.filepath)
render_scene(s,base.with_suffix('.png'),None,'CUDA')
s.camera.location=(143,-197,166)
s.camera.rotation_euler=(Vector((0,-4,51))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.lens=70
render_scene(s,base.with_name(base.stem+'-angle.png'),None,'CUDA')
