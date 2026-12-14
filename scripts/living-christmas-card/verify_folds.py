"""Check actual solidified mountain vertices against the moving cover."""
import bpy
from mathutils import Vector

scene=bpy.context.scene
lid=scene.objects["Spine"]
peaks=[o for o in scene.objects if o.name.startswith(("Peak","Snowcap"))]
assert len(peaks)==42
original=scene.frame_current
worst=(100,None)
try:
    for tick in range(145*2,232*2+1):
        scene.frame_set(tick//2, subframe=(tick%2)*.5)
        graph=bpy.context.evaluated_depsgraph_get()
        normal=lid.matrix_world.to_quaternion() @ Vector((0,1,0))
        # The moon protrudes 0.048 units from the hinge plane.
        front=lid.matrix_world.translation.dot(normal)-.048*lid.scale.y
        gap=min(front-(obj.matrix_world @ v.co).dot(normal)
                for part in peaks for obj in [part.evaluated_get(graph)]
                for v in obj.data.vertices)
        worst=min(worst,(gap,tick/2))
finally:
    scene.frame_set(original)
print("Minimum clearance in mm and frame",worst[0]*100,worst[1])
assert worst[0]>.005, "Mountain intersects cover or its decorations"

