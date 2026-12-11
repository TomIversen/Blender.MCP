"""Add an approaching bus and animated headlights to The Last Bus Stop."""

import math
from mathutils import Vector

import bpy


def animate(scene):
    collection=bpy.data.collections.new("Approaching bus")
    scene.collection.children.link(collection)

    def obj(name,data,parent=None):
        item=bpy.data.objects.new(name,data)
        collection.objects.link(item)
        item.parent=parent
        return item

    rig=obj("Bus • approach root",None)

    def material(name,color,rough=.40,metal=0,glow=0):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        shader=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        for key,value in (("Base Color",(*color,1)),("Roughness",rough),("Metallic",metal),
                          ("Emission Color",(*color,1)),("Emission Strength",glow)):
            shader.inputs[key].default_value=value
        return m

    teal=material("Bus • ocean enamel",(.045,.232,.248),.30,.31)
    cream=material("Bus • ivory trim",(.78,.686,.49),.45)
    dark=material("Bus • rubber and trim",(.028,.047,.063),.59)
    steel=material("Bus • brushed steel",(.37,.44,.46),.29,.69)
    glass=material("Bus • tinted glass",(.034,.125,.153),.22,.22)
    warm=material("Bus • warm interior glazing",(.56,.29,.086),.33,.05,.55)
    headlights=material("Bus • tungsten headlamps",(1,.68,.34),.27,0,8)
    tail=material("Bus • red tail lamps",(.83,.042,.026),.35,0,2)

    def box(name,position,size,m,edge=.018):
        x,y,z=(axis/2 for axis in size)
        data=bpy.data.meshes.new(name)
        data.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                        [],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        data.update()
        data.materials.append(m)
        item=obj(name,data,rig)
        item.location=position
        if edge:
            bevel=item.modifiers.new("Rounded edges","BEVEL")
            bevel.width,bevel.segments=edge,4
            item.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return item

    def wheel(name,position,radius,width,m):
        segments=32
        v=[(radius*math.cos(i*math.tau/segments),y,radius*math.sin(i*math.tau/segments))
           for y in (-width/2,width/2) for i in range(segments)]
        faces=[(i,i+segments,(i+1)%segments+segments,(i+1)%segments) for i in range(segments)]
        faces.extend([tuple(range(segments)),tuple(reversed(range(segments,2*segments)))])
        data=bpy.data.meshes.new(name)
        data.from_pydata(v,[],faces)
        data.materials.append(m)
        data.update()
        item=obj(name,data,rig)
        item.location=position
        for poly in data.polygons:
            poly.use_smooth=poly.index<segments
        return item

    box("Bus • lower body",(0,0,.63),(2.92,.91,.62),teal,.109)
    box("Bus • upper cabin",(0,0,1.108),(2.89,.899,.59),teal,.093)
    box("Bus • undercarriage",(0,0,.373),(2.71,.728,.207),dark,.05)
    box("Bus • ivory roof",(0,0,1.425),(2.91,.929,.16),cream,.073)
    box("Bus • front bumper",(1.445,0,.493),(.125,.906,.115),steel,.029)
    box("Bus • rear bumper",(-1.445,0,.493),(.116,.906,.115),dark,.026)
    box("Bus • windshield",(1.447,0,1.137),(.043,.774,.391),glass,.041)
    box("Bus • windshield divider",(1.473,0,1.135),(.017,.026,.36),dark,.004)
    box("Bus • destination casing",(1.459,0,1.365),(.043,.543,.105),dark,.018)
    typeface=bpy.data.curves.new("Bus route display","FONT")
    typeface.body,typeface.size,typeface.align_x,typeface.align_y="07   LAST STOP",.059,"CENTER","CENTER"
    typeface.materials.append(headlights)
    display=obj("Bus • route display",typeface,rig)
    display.location=(1.487,0,1.366)
    display.rotation_euler=(math.pi/2,0,math.pi/2)
    for y in (-.25,.25):
        box("Bus • headlamp bezel",(1.462,y,.702),(.078,.187,.160),dark,.026)
        box("Bus • bright headlamp",(1.506,y,.704),(.025,.143,.105),headlights,.023)
        box("Bus • tail lamp",(-1.471,y,.666),(.032,.099,.118),tail,.019)
        data=bpy.data.lights.new("Bus • moving high beam","SPOT")
        data.color=(1,.68,.37)
        data.spot_size=math.radians(48)
        data.spot_blend=.69
        data.shadow_soft_size=.11
        lamp=obj("Bus • moving high beam",data,rig)
        lamp.location=(1.535,y,.704)
        lamp.rotation_euler=Vector((1.0,.10,-.18)).to_track_quat("-Z","Y").to_euler()
        for frame,energy in ((1,0),(10,0),(19,330),(75,330),(96,255)):
            data.energy=energy
            data.keyframe_insert(data_path="energy",frame=frame)
    spinning=[]
    for side in (-1,1):
        y=side*.454
        box("Bus • continuous ivory stripe",(0,y,.881),(2.73,.025,.085),cream,.014)
        for i in range(5):
            x=-1.15+i*.479
            box("Bus • window rubber seal",(x,y,1.149),(.428,.032,.334),dark,.025)
            box("Bus • passenger window",(x,y+side*.018,1.151),(.369,.021,.274),warm if i%2==0 else glass,.016)
        for x in (-.91,.914):
            spinning.append(wheel("Bus • tire",(x,side*.420,.452),.223,.157,dark))
            spinning.append(wheel("Bus • hubcap",(x,side*.508,.452),.114,.027,steel))
    for frame,x in ((1,-8.02),(15,-7.75),(33,-5.79),(57,-3.66),(76,-2.20),(86,-1.78),(96,-1.78)):
        rig.location=(x,-1.025,0)
        rig.keyframe_insert(data_path="location",frame=frame)
        for part in spinning:
            part.rotation_euler.y=(x+8.02)/.223
            part.keyframe_insert(data_path="rotation_euler",frame=frame,index=1)
    scene.render.fps=24
    scene.render.fps_base=1
    scene.frame_start,scene.frame_end=1,96
    for title,frame in (("Quiet roadside",1),("Headlights appear",19),("Bus pulls in",76),("Bus stops",86)):
        scene.timeline_markers.new(title,frame=frame)
    scene.frame_set(1)
