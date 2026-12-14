"""Inspect the timeline, all camera exports and encoded movies."""
import bpy, sys
from pathlib import Path

base=Path(sys.argv[-1]).resolve()
s=bpy.context.scene
assert s.frame_end==720 and s.render.fps==24
assert len([o for o in s.objects if o.type=="CAMERA"])==13


def verify_compositor(scene):
    assert scene.render.use_compositing
    tree = scene.compositing_node_group
    output = next(n for n in tree.nodes if n.type == "GROUP_OUTPUT" and n.is_active_output)
    grain = output.inputs["Image"].links[0].from_node
    bloom = grain.inputs["Input"].links[0].from_node
    glow = bloom.inputs["Image"].links[0].from_node
    assert glow.inputs["Image"].links[0].from_node.type == "R_LAYERS"
    assert grain.node_tree.library is None
    for node, settings in (
        (glow, {"Type": "Fog Glow", "Quality": "Low", "Size": 0.8}),
        (bloom, {"Type": "Bloom", "Quality": "Medium", "Strength": 1 / 6}),
        (grain, {"Preset": "Super 8 mm", "Factor": 0.4, "Animated": True}),
    ):
        assert not node.mute
        for key, expected in settings.items():
            socket = node.inputs[key]
            assert not socket.is_linked
            value = socket.default_value
            if isinstance(expected, float):
                assert abs(value - expected) < 1e-6, (key, value)
            else:
                assert value == expected, (key, value)


verify_compositor(s)
print("Verified Fog Glow, Bloom and animated Super 8 mm grain")
for i in range(1,13):
    image=base.with_name(base.name+("" if i==1 else f"-{i:02}")+".png")
    still=bpy.data.images.load(str(image))
    assert tuple(still.size)==((3840,2160) if i==1 else (1920,1080))
    bpy.data.images.remove(still)
for suffix,frames,dims in [("",720,(1920,1080)),("-loop",96,(1280,720)),("-portrait",720,(720,1280))]:
    clip=bpy.data.movieclips.load(str(base)+suffix+".mp4")
    assert tuple(clip.size)==dims and clip.frame_duration==frames and abs(clip.fps-24)<.001
    print("Verified",clip.name,dims,frames,clip.fps)
print("All 12 views verified")

