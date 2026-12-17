"""Render small shot checks outside the scene deliverables."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_scene import configure_device
args=sys.argv[sys.argv.index("--")+1:]
out=Path(args[0]).resolve()
out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
configure_device(s,"CUDA")
s.render.resolution_percentage=11
s.cycles.samples=3
for f in map(int,args[1:]):
    s.frame_set(f)
    s.render.filepath=str(out/f"preview-{f}.png")
    bpy.ops.render.render(write_still=True)
