"""Check the stored camera, phenology and snow contact before rendering."""
import bpy


s = bpy.context.scene
assert s.cycles.device == 'GPU' and s.render.engine == 'CYCLES'
assert (s.frame_current,s.frame_end,s.render.fps)==(457,720,24)
markers = [s.camera,s.objects['Split trunk'],s.objects['Pale boulder'],s.objects['Mirror lake']]
matrices = [ob.matrix_world.copy() for ob in markers]
leaves = [o for o in s.objects if o.name.startswith('Leaves ')]
buds = [o for o in s.objects if o.name.startswith('Rosettes')]
assert len(leaves)==len(buds)==24
cap = s.objects['Snow on upper bark']
cover = cap.data.shape_keys.key_blocks['Accumulation']
wood = markers[1].data.vertices
# Both side edges of every snow strip stay embedded in the matching bark ring.
for i in range(len(wood)//12):
    for j in (0,6):
        assert (cover.data[i*7+j].co-wood[i*12+j].co).length < .005
prev = None
for f in range(1,721):
    s.frame_set(f)
    assert all(o.matrix_world==m for o,m in zip(markers,matrices))
    vals = [o.data.shape_keys.key_blocks[1].value for o in leaves+buds]
    if prev:
        assert max(abs(a-b) for a,b in zip(vals,prev))<.045
    if f==335:
        assert max(vals[:24])<.001
    if f in (1,720):
        assert min(vals)>.999
    if f==457:
        assert cover.value==0 and cap.hide_render
        assert sum(o.scale.x>.1 and o.location.z<1 for o in s.objects if o.name.startswith('Windfall'))>=4
    if f==720:
        assert cover.value>.99
    prev = vals
print('GPU Compute | 720 frames | fixed landmarks | 24 canopy patches | snow edges conform')


