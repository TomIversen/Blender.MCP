"""Inspect the timeline, all camera exports and encoded movies."""
import bpy, sys
from pathlib import Path

base=Path(sys.argv[-1]).resolve()
s=bpy.context.scene
assert s.frame_end==720 and s.render.fps==24
assert len([o for o in s.objects if o.type=="CAMERA"])==13


def verify_greeting(scene):
    for name, start, end in (("Greeting", 151, 182), ("Personal message", 166, 193)):
        obj = scene.objects[name]
        action = obj.animation_data.action
        curves = [c for layer in action.layers for strip in layer.strips
                  for bag in strip.channelbags for c in bag.fcurves if c.data_path == "scale"]
        assert sorted(c.array_index for c in curves) == [0, 1, 2]
        for curve in curves:
            assert [k.co.x for k in curve.keyframe_points] == [start, end], name
            assert curve.evaluate(start) < 0.001
            assert all(abs(curve.evaluate(f) - 1) < 1e-6 for f in (end, 193, 720))
    ink = scene.objects["Personal message"].active_material
    assert ink != scene.objects["Sign"].active_material
    shader = next(n for n in ink.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    assert shader.inputs["Emission Strength"].default_value == 1.0


verify_greeting(s)
print("Verified greeting timing and personal message emission")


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
            if node == grain and key == "Factor" and "--edited" in sys.argv:
                link = socket.links[0]
                noise = link.from_node
                assert noise.type == "TEX_NOISE" and link.from_socket.name == "Factor"
                time = noise.inputs["W"].links[0]
                assert time.from_node.type == "SCENE_TIME" and time.from_socket.name == "Frame"
                continue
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
for suffix,frames,dims in [("",720,(1920,1080)),("-loop",96,(1920,1080)),("-portrait",720,(720,1280)),("-portrait-loop",96,(720,1280))]:
    clip=bpy.data.movieclips.load(str(base)+suffix+".mp4")
    assert tuple(clip.size)==dims and clip.frame_duration==frames and abs(clip.fps-24)<.001
    print("Verified",clip.name,dims,frames,clip.fps)
print("All 12 views verified")

