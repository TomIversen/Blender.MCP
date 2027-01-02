"""Frame 1 is t=0. All rig motion is baked to editable Blender channels."""
from math import sin,cos
import bpy
from scene_tools import key, Stage

def animate(scene,sub,head,rotor,pulse,drift,fish):
    for t,label in [(0,'The shelf'),(8,'Sweep the colonnade'),(20,'Shelf break'),(25,'Two towers')]:
        scene.timeline_markers.new(label,frame=1+24*t)
    for frame in range(1,723,6):
        t=(frame-1)/24
        key(sub,'location',frame,(-.7+.65*sin(.39*t),1.54*t,3.12+.29*sin(.77*t)+.65*sin(.25*t)))
        key(sub,'rotation_euler',frame,(.035*cos(.77*t),.073*sin(.57*t),-.16+.15*sin(.39*t)))
        key(rotor,'rotation_euler',frame,(0,12*t,0))
    for t,yaw,pitch in [(0,.27,.24),(3,.47,.4),(5,.72,.52),(7,.21,.43),(8,.12,.3),(11,.58,.17),(14,.78,.12),(17,1.02,.35),(20,.04,.48),(25,-.38,.72),(30,.05,.79)]:
        key(head,'rotation_euler',1+24*t,(-pitch,0,yaw))
    # Camera and aim point have independent curves to keep the pitch continuous.
    track=scene.camera
    aim=bpy.data.objects.new('Point of regard',None)
    scene.collection.objects.link(aim)
    follow=track.constraints.new('TRACK_TO')
    follow.target=aim
    follow.track_axis='TRACK_NEGATIVE_Z'
    follow.up_axis='UP_Y'
    for t,eye,target,lens in [
        (0,(5.8,-4.9,4.35),(-.4,1,3.1),36),
        (5,(5.9,3.4,4.32),(-.55,8.95,3.1),34),
        (8,(5.9,8.1,4.55),(-.8,13.8,3.5),32),
        (13,(6.1,14.5,6.5),(-1.3,21.6,3),30),
        (17,(5.8,19.5,4.65),(-1.2,27.3,3),32),
        (20,(5.1,23.7,5.25),(-.1,32.7,2.8),33),
        (23,(4.35,26,6.3),(0,37.6,2.6),32),
        (25,(3.7,23,9.35),(0,43,2.45),30),
        (27.5,(3,14,18),(0,51,1.2),26),
        (30,(1,-16,46),(0,55,0),19)]:
        f=1+24*t
        key(track,'location',f,eye)
        key(aim,'location',f,target)
        key(track.data,'lens',f,lens)
    for i,m in enumerate(pulse):
        socket=Stage.shader(m).inputs['Emission Strength']
        f=1+int(24*(i*2/1.54+.7))
        for dt,value in [(-25,.07),(4,19),(46,4.3),(124,1.7)]:
            key(socket,'default_value',f+dt,value)
    for i,o in enumerate(drift):
        for j in range(9):
            key(o,'location',1+j*90,(.56*sin(i+j*.87)+j*.13,.24*cos(i+j*.77),j*(.22+i*.044)))
    for i,o in enumerate(fish):
        for j in range(16):
            key(o,'location',1+48*j,(-14-i*8+2.4*j,19+i*19+sin(.63*j),6+i*1.4+.56*sin(i+j*.77)))

