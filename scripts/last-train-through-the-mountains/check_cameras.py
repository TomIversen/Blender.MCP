"""Check the saved edit without rebuilding any camera or train transforms."""
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy

CUTS = (1,145,289,481,673,817,961)


class Edit:
    def __init__(self,scene):
        self.cameras = {m.frame:m.camera for m in scene.timeline_markers if m.camera}
        assert tuple(sorted(self.cameras))==CUTS and len(set(self.cameras.values()))==7
        self.eye = self.rotation = None
        self.max_step = self.max_angle = 0
        self.hold = None

    def check(self,s,f,vehicles):
        start = max(k for k in CUTS if k<=f)
        cam = s.camera
        assert cam==self.cameras[start], (f,cam.name)
        mat = cam.matrix_world
        eye = mat.translation
        rot = mat.to_quaternion()
        if f!=start:
            step = (eye-self.eye).length
            angle = self.rotation.rotation_difference(rot).angle
            self.max_step = max(self.max_step,step)
            self.max_angle = max(self.max_angle,angle)
            assert step<.87 and angle<.065,(f,step,angle)
        self.eye,self.rotation = eye.copy(),rot.copy()
        if f==577:
            reference = bpy.data.objects['Valley overlook']
            assert (eye-reference.location).length<.0001 and cam.data.lens==42
            assert (rot @ Vector((0,0,-1))-(Vector((0,0,-.7))-eye).normalized()).length<.00001
        if f>=145:
            # The forward tangent must project toward screen right, even when
            # the camera matches train speed or the locomotive is offscreen.
            body = vehicles[-1] if f>=961 else vehicles[0]
            tangent = body.matrix_world.to_3x3().col[0]
            assert tangent.dot(mat.to_3x3().col[0])>0,(f,cam.name)
        if 289<=f<817:
            p = vehicles[0].matrix_world @ Vector((0,0,1 if f>=673 else 2))
            x,y,z = world_to_camera_view(s,cam,p)
            assert .015<x<.985 and .015<y<.985 and z>0,(f,x,y,z)
        if start==817:
            sign = bpy.data.objects['Platform name board']
            for vertex in sign.data.vertices:
                x,y,z = world_to_camera_view(s,cam,vertex.co)
                assert .03<x<.97 and .03<y<.97 and z>0,(f,x,y,z)
        if f==1056:
            self.hold = mat.copy()
        if f>=1056:
            assert self.hold==mat
        if f==1080:
            print('Camera checks passed. Maximum within-shot step %.3f m, angle %.4f rad.'%
                  (self.max_step,self.max_angle))
