"""Motion and render checks for the four Docker flights."""
import sys
from pathlib import Path
import bpy

s = bpy.context.scene
path = Path(bpy.data.filepath)
assert s.cycles.device == 'GPU' and s.render.engine == 'CYCLES'
assert s.camera and s.frame_current == 1 and s.render.fps == 24
assert s.frame_end == 24*s['seconds']
print(s.name,len(s.objects),'objects',s.frame_end,'frames',s.cycles.device)
actor = bpy.data.objects[s['actor']]
start = actor.matrix_world.copy()
camera_start = s.camera.matrix_world.copy()
s.frame_set(s.frame_end)
end = actor.matrix_world.copy()
if actor.name == 'Endurance':
    assert s.camera.matrix_world == camera_start
    assert len([o for o in actor.children if o.name.startswith('Sector ')]) == 12
    assert abs(actor.rotation_euler.y - 2.35619) < .001
elif actor.name == 'Inspection lift':
    assert start.translation.z - end.translation.z > 8
    for name in ('NOSTROMO', 'USCSS   /   1809246', '04'):
        letters = s.objects[name]
        plate = letters.parent
        front = min(v.co.y for v in plate.data.vertices)
        evaluated = letters.evaluated_get(bpy.context.evaluated_depsgraph_get())
        points = [letters.matrix_local @ v.co for v in evaluated.to_mesh().vertices]
        evaluated.to_mesh_clear()
        assert min(p.y for p in points) < front < max(p.y for p in points), name
        for axis in (0, 2):
            edge = [v.co[axis] for v in plate.data.vertices]
            inset = plate.modifiers['Machined edge'].width
            assert all(min(edge)+inset < p[axis] < max(edge)-inset for p in points), name
        print('Verified plate contact:', name)
elif actor.name == 'Tracking camera':
    assert (end.translation-start.translation).length > 30
elif actor.name == 'Serenity':
    assert end.translation.z - start.translation.z > 3
    for side in ['Port','Starboard']:
        assert abs(bpy.data.objects[side+' tilt'].rotation_euler.x + 1.5708) < .001
else:
    raise ValueError(actor.name)
print('Verified motion:', actor.name, start.translation[:], end.translation[:])
if sys.argv[-1]=='preview':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from render_scene import configure_device
    configure_device(s,'CUDA')
    s.cycles.samples=5
    s.render.resolution_percentage=34
    for i,f in enumerate([1,s.frame_end//2,s.frame_end] + ([75,151,195,285,350,388,426] if actor.name=="Tracking camera" else [])):
        s.frame_set(f)
        s.render.filepath=str(path.parent/f'preview-{i}.png')
        bpy.ops.render.render(write_still=True)
s.frame_set(1)
