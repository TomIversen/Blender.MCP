"""Check the saved framing, wheel travel, overtaking sequence and gate cues."""
from math import atan2, pi

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def check_race(scene):
    red = scene.objects["7   /   Rally GT"]
    green = scene.objects["24   /   Alpine 4x4"]
    flag = scene.objects["Finish flag"]
    barrier = scene.objects["Starting arm"]
    assert scene.frame_current == 205 and scene.frame_end == 384
    assert scene.render.fps / scene.render.fps_base == 48
    wheels = {car: [o for o in car.children if o.name.startswith("Axle")] for car in (red, green)}
    assert all(len(group) == 4 for group in wheels.values())
    last_position, last_angle = {}, {}
    for frame in range(1, scene.frame_end + 1):
        scene.frame_set(frame)
        for car in (red, green):
            center = car.location + Vector((0, 0, .43))
            view = world_to_camera_view(scene, scene.camera, center)
            assert 0 < view.x < 1 and 0 < view.y < 1 and view.z > 0, (frame, car.name)
            step = (car.location - last_position.get(car, car.location)).length
            last_position[car] = car.location.copy()
            for wheel in wheels[car]:
                angle = wheel.rotation_euler.y
                delta = angle - last_angle.get(wheel, angle)
                last_angle[wheel] = angle
                # Allow the inner and outer tires to follow different radii.
                rolled = delta * wheel.location.z
                assert abs(rolled-step) < .14*step + 1e-5, (frame, wheel.name, rolled, step)
                assert 0 <= delta < pi/2, (frame, wheel.name, delta)
        if frame == 1:
            assert red.location.y == green.location.y and barrier.rotation_euler.y == 0
        elif frame == 41:
            assert barrier.rotation_euler.y < -1.5
        elif frame == 205:
            assert red.location.y < green.location.y and red.location.x < green.location.x
            lead = 5 * (atan2(green.location.y, green.location.x) - atan2(red.location.y, red.location.x))
            assert abs(lead - 1) < .05, lead  # Half of the two-unit body length.
            assert abs(scene.camera.location.z - (.78 + .203)) < .05
        elif frame == 279:
            assert max(red.location.y, green.location.y) < -6
        elif frame == 315:
            # The noses are one unit ahead of the origins on the final straight.
            assert green.location.y - 1 < flag.location.y < red.location.y - 1
            assert flag.rotation_euler.z == 0
        elif frame == 323:
            assert flag.rotation_euler.z > 1.5
    scene.frame_set(205)
    print("Verified framing, eight rolling wheels, gate, lead change and finish flag.")


if __name__ == "__main__":
    check_race(bpy.context.scene)
