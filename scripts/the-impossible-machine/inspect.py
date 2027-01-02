"""Frame-by-frame checks on the keyframed model, independent of the renderer."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi, hypot
from bpy_extras.object_utils import world_to_camera_view

s=bpy.context.scene
assert s.cycles.device=='GPU'
assert (s.frame_start,s.frame_end,s.frame_current,s.render.fps)==(1,1080,841,24)
o=s.objects
ball=o['Red marble']
tiles=[o['Sugar hinge %d'%i] for i in range(7)]
cup=o['Cup carriage']
pot=o['Hinged pot']
liquid=o['Coffee level']
flow=o['Coffee stream']
def close(x,y,eps=.001):
    assert abs(x-y)<eps,(f,x,y)
def visible(point):
    p=world_to_camera_view(s,s.camera,point)
    assert p.z>0 and 0<p.x<1 and 0<p.y<1,(f,p)

def rectangle_distance(ob,point):
    local=ob.matrix_world.inverted()@point
    return hypot(max(0,abs(local.x)-ob.dimensions.x/2),
                 max(0,abs(local.y)-ob.dimensions.y/2))

def collision_mesh(name):
    item=o[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=item.data
    return BVHTree.FromPolygons([item.matrix_world@v.co for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])

def check_swing():
    parts=['Shelf bolt','Lock pin','Shelf bearing','Scale beam','Scale pan']
    for a in ['Shelf arm','Weight pawl']:
        moving=collision_mesh(a)
        for b in parts:
            assert not moving.overlap(collision_mesh(b)),(f,a,b)

def check_mechanism():
    # Adjacent nominal rectangles touch on one of two opposite faces.
    for i,(left,right) in enumerate(zip(tiles,tiles[1:])):
        if i==5 and f>=297:
            # The last corner has moved beyond the reach of block six.
            relative=left.matrix_world.inverted()@right.matrix_world
            assert min((relative@Vector((x,0,z))).z for x in (-.34,0) for z in (0,.84))>=.84
            continue
        if f<217+i*12:
            continue
        if left.rotation_euler.y>=right.rotation_euler.y:
            tip=right.matrix_world.inverted()@left.matrix_world@Vector((0,0,.84))
            close(tip.x,-.34)
            assert -.001<=tip.z<=.841,(f,i,tip.z,right.rotation_euler.y)
        else:
            foot=left.matrix_world.inverted()@right.matrix_world@Vector((-.34,0,0))
            close(foot.x,0)
            assert 0<=foot.z<=.84
    if f>=301:
        close(tiles[-2].rotation_euler.y,pi/2)
        end=tiles[-2].matrix_world@Vector((0,0,.84))
        close(end.z,3.7)
        assert end.x<tiles[-1].location.x-.08
        # The whole last block stays flat relative to the brass pan.
        local=o['Scale pan'].matrix_world.inverted()@tiles[-1].matrix_world
        for z in (.014,.826):
            p=local@Vector((0,0,z))
            close(p.z,.04)
            assert abs(p.x)<.52
    pan,beam=o['Scale pan'],o['Scale beam']
    close(pan.location.z-pan.dimensions.z/2-beam.location.z-beam.dimensions.z/2,.10)
    shelf,arm=o['Weight pawl'],o['Shelf arm']
    bolt=o['Shelf bolt'].matrix_world.translation
    assert rectangle_distance(shelf,bolt)>.46
    assert bolt.z-o['Shelf bolt'].dimensions.z/2>arm.matrix_world.translation.z+arm.dimensions.z/2
    pin=o['Lock pin'].matrix_world
    top=pin@Vector((0,0,.237))
    if f<=301:
        assert .037<=rectangle_distance(arm,top)<.045
        close(o['Drive weight'].location.z-.39,shelf.matrix_world.translation.z+.058)
    if f>=319:
        assert top.z<3.90
    if f>=333:
        for part in (arm,shelf):
            assert rectangle_distance(part,o['Drive weight'].location)>.34

for f in range(1,1081):
    s.frame_set(f)
    check_mechanism()
    if 300<=f<=374:
        check_swing()
    p=ball.location
    if f<=205 or 1000<=f<=1032:
        visible(p)
    if f<=33:
        close((o['Release lever'].matrix_world.inverted()@p).z,.235)
    if 49<=f<=193:
        close(((p.x+5.75)**2+p.y**2)**.5,1.46)
        close(p.z,6.9-3.2*(f-49)/144+.235)
    if f==205:
        close(p.x+.235,tiles[0].location.x-.34)
    for i,hinge in enumerate(tiles):
        start=205+12*i
        if f<=start:
            close(hinge.rotation_euler.y,0)
        if start<=f<=start+12:
            visible(hinge.matrix_world@Vector((0,0,.42)))
        if i and f==start:
            corner=tiles[i-1].matrix_world@Vector((0,0,.84))
            close(corner.x,hinge.location.x-.34)
    if f<=301:
        close(o['Balance'].rotation_euler.y,0)
    if f==301:
        tip=tiles[-1].matrix_world@Vector((0,0,.84))
        close(tip.z,o['Balance'].location.z)
        visible(tip)
    if f<=333:
        close(o['Drive weight'].location.z,4.44)
        close(cup.location.x,-2.30)
    if f==333:
        assert o['Shelf spindle'].rotation_euler.z>1.4
    if 333<=f<=625:
        close((4.44-o['Drive weight'].location.z)*6.06/3.5,cup.location.x+2.3)
        close(o['Main pulley'].rotation_euler.y*.59,4.44-o['Drive weight'].location.z)
    if f<=625: close(o['Cup latch'].rotation_euler.y,0)
    if f==625:
        close(cup.location.x+.96,o['Cup latch'].location.x-.07)
        visible(cup.location+Vector((.96,-.67,0)))
    if f<=647: close(pot.rotation_euler.y,0)
    close(pot.rotation_euler.y,o['Cradle wheel'].rotation_euler.y)
    close(o['Escapement pinion'].rotation_euler.y+2*pot.rotation_euler.y,pi/16)
    assert liquid.hide_render==(f<761)
    assert flow.hide_render==(f<753 or f>935)
    if not flow.hide_render:
        points=flow.data.splines[0].points
        tip=Vector(points[0].co[:3])
        visible(tip)
        if f<=926:
            assert (tip-pot.matrix_world@Vector((-2.17,0,1.21))).length<.001
        if f>=761:
            close(points[-1].co.z,liquid.location.z+.023)
        for point in points:
            if point.co.z<2.07:
                assert abs(point.co.x-cup.location.x)+point.radius*.084<.42
    if f>=761:
        z=liquid.location.z+.023
        close(cup.location.x,liquid.location.x)
        assert 1<=z<2.07
        inner=min(.43+.13*(z-1)/.14,.56+.11*(z-1.14)/.20,.67+.065*(z-1.34)/.66)
        close(liquid.scale.x,inner)
        for name in ["Crema","Ripple 0","Ripple 1","Ripple 2"]:
            band=o[name]
            for knot in band.data.splines[0].points:
                q=band.matrix_world@Vector(knot.co[:3])
                assert (q.xy-cup.location.xy).length+.043*band.scale.x<inner
    if f<=913:close(o['Return weight'].location.z,5.18)
    if f>=988:close(pot.rotation_euler.y,0)
    if f==1003:
        close(o['Sliding escapement'].location.y-.39,p.y)
    if f>=1034:
        close(p.z-.235,.54)
        close(p.x,o['Catch saucer'].location.x)
        close(p.y,o['Catch saucer'].location.y)
print('1080 frames checked. Release, seven sugar pivots, balance, shelf clearance, drive, latch, gear ratio, pour and landing passed.')

