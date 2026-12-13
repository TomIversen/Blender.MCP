"""Check the saved camera framing, overtaking sequence and gate cues."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def check_race(scene):
    red = scene.objects["7   /   Rally GT"]
    green = scene.objects["24   /   Alpine 4x4"]
    flag = scene.objects["Finish flag"]
    barrier = scene.objects["Starting arm"]
    assert scene.frame_current == 103 and scene.frame_end == 192
    for frame in range(1, 193):
        scene.frame_set(frame)
        for car in (red, green):
            center = car.location + Vector((0, 0, .43))
            view = world_to_camera_view(scene, scene.camera, center)
            assert 0 < view.x < 1 and 0 < view.y < 1 and view.z > 0, (frame, car.name)
        if frame == 1:
            assert red.location.y == green.location.y and barrier.rotation_euler.y == 0
        elif frame == 21:
            assert barrier.rotation_euler.y < -1.5
        elif frame == 103:
            assert red.location.y < green.location.y and red.location.x < green.location.x
        elif frame == 140:
            assert max(red.location.y, green.location.y) < -6
        elif frame == 158:
            # The noses are one unit ahead of the origins on the final straight.
            assert green.location.y - 1 < flag.location.y < red.location.y - 1
            assert flag.rotation_euler.z == 0
        elif frame == 162:
            assert flag.rotation_euler.z > 1.5
    scene.frame_set(103)
    print("Verified both cars in frame throughout the race, gate, lead change and finish flag.")


if __name__ == "__main__":
    check_race(bpy.context.scene)
