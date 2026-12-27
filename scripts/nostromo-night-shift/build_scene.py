"""Nostromo on the Night Shift."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from flight_tools import *

def plate_label(plate, text, z, size, material):
    # Box vertices are in parent space. Embed half the relief in the front face.
    x = sum(v.co.x for v in plate.data.vertices) / len(plate.data.vertices)
    front = min(v.co.y for v in plate.data.vertices)
    lettering = label(text, (x, front, z), size, material)
    lettering.parent = plate
    lettering.data.extrude = .001

scene=start(__file__,'Nostromo on the Night Shift',10,(.008,.017,.036))
hull=worn('Tarnished plate',(.32,.32,.29))
alloy=worn('Grey alloy',(.48,.46,.41))
iron=paint('Blackened steel',(.073,.088,.103))
black=paint('Exhaust wells',(.009,.014,.021))
silver=paint('Steel',(.33,.39,.46),.73)
yellow=worn('Hazard ochre',(.95,.51,.032))
brass=worn('Oxidised copper',(.44,.19,.056))
white=paint('Arc lights',(.57,.84,1),0,6)
warm=paint('Sodium lamps',(1,.39,.072),0,6)
red=paint('Warning',(1,.009,.002),0,6)
group('01   Nostromo • keel')
ship=pivot('USCSS Nostromo')
attach(ship)
box((0,16,2),16,32,13,hull,b=1.3,name='Main hull')
box((0,29,2),11,26,10,iron,b=1)
box((0,40,4),21,12,8,hull,b=1.5)
box((0,45,4),19,3,2,black,b=.55)
for j in range(36):
    box((j*.5-9,46.57,4),.32,.12,.56,pick([white,iron,warm]))
for i in range(5):
    box((0,21,9+i*1.1),13-i*1.5,14-i,1.3,pick([iron,hull,alloy]),b=.23)
for x in [-5,0,5]:
    rod((x,16,9),(x,16,23-abs(x)),.28,silver)
    for j in range(4):
        box((x,16,13+j*1.5),1,.88,.77,iron)
for s in [-1,1]:
    group('02   Drive '+str(s))
    x=s*11
    c=V((x,0,2))
    lathe('Engine drum',c,Y,[(-2,6.8),(1,8.55),(11,8.55),(17,7.2),(26,4.7)],hull,24)
    for y,r in [(-2,6.95),(-1,7.62),(1,8.65),(5,8.66),(12,8.5),(17,7.32)]:
        rim(c+Y*y,Y,r,.49,.45,iron)
    rod(c-Y*2.2,c,6.71,black,64)
    for j in range(7):
        a=j*tau/6
        q=c+V((cos(a)*3.84,0,sin(a)*3.84)) if j<6 else c
        r=1.79 if j<6 else 2.04
        lathe('Drive nozzle',q,Y,[(-2.25,r),(-3.23,r*.82),(-3.32,r*.69),(-2.37,r*.54)],iron,36,False)
        rim(q-Y*3.31,Y,r*.8,.15,.16,silver)
        rim(q-Y*2.55,Y,r*.58,.08,.17,brass)
        for k in range(16):
            u=V((cos(k*tau/16),0,sin(k*tau/16)))
            rod(q+u*r-Y*2.24,q+u*r*.81-Y*3.21,.05,brass if k%4==0 else silver,6)
    for i in range(48):
        a=i*tau/48
        d=V((cos(a),0,sin(a)))
        m=yellow if i%12 in [0,1,2] else pick([hull,alloy,iron])
        rod(c+d*6.6-Y*2.5,c+d*8.43+Y*1.1,.395,m,6)
        rod(c+d*8.46+Y,c+d*8.46+Y*11,.24,pick([iron,alloy,brass]),8)
        q=c+d*6.14-Y*2.45
        o=box(O,.86,.54,.71,m,b=.06)
        o.location=q
        o.rotation_euler.y=-a
        if i%3==0:
            rod(q-Y*.36,q-Y*.28,.104,warm if i%9 else red)
        for k in range(3):
            rod(q+d*(.08*k)-Y*.31,q+d*(.08*k+.042)-Y*.31,.032,iron,6)
    box((x,12,10),7,14,3,iron,b=.36)
    for j in range(8):
        box((x,6+j*1.48,11.5),6.4,.61,.81,hull,b=.12)
    box((s*14,18,-4),6,21,5,hull,b=.5)
    for i in range(10):
        box((s*14,8+i*1.6,-6.5),5,.54,.36,iron)
group('03   Service galleries')
box((0,-1,2),6,5,16,iron,b=.55)
for i in range(21):
    x=-2.63+i*.263
    y=-3.59-rand(0,.18)
    rod((x,y,-5),(x,y,9),.108,pick([hull,silver,brass,iron]))
    for j in range(6):
        rod((x,y,j*2-4),(x,y,j*2-3.76),.155,iron)
for j in range(4):
    z=j*4-5
    box((0,-3.89,z),5.7,.39,.63,hull)
    for i in range(12):
        box((i*.45-2.46,-4.1,z),.19,.08,.41,yellow if i%3 else black)
plate = box((0,-4.01,4.65),5.8,.27,2.25,black,b=.11,name='Nostromo nameplate')
plate_label(plate,'NOSTROMO',4.8,.79,alloy)
plate_label(plate,'USCSS   /   1809246',4.1,.26,yellow)
for s in [-1,1]:
    for j in range(10):
        x=s*(1+j*1.6)
        box((x,3,-6.1),1.42,11,1.1,iron,b=.11)
        for k in range(4):
            rod((x+k*.31-.46,-2.59,-6.68),(x+k*.31-.46,7,-6.68),.11,pick([brass,silver,hull]))
        box((x,-2.55,-6.13),1,.26,.24,white if j%2 else warm)
attach()
stars()
group('04   Suspended gantry')
for x in [2.51,5.49]:
    beam((x,-9.4,13),(x,9,13),.38,.39,iron)
    beam((x,-8,13),(x,2,9),.26,.32,hull)
    for y in [-8.71,-7.29]:
        box((x,y,12.7),.61,.62,.55,yellow,b=.08)
lift=pivot('Inspection lift')
attach(lift)
box((0,0,-.72),3.2,1.64,.26,iron,b=.06)
for j in range(15):
    box((j*.206-1.45,0,-.56),.14,1.55,.083,silver)
for s in [-1,1]:
    for t in [-1,1]:
        x,y=s*1.49,t*.71
        rod((x,y,-.71),(x,y,.78),.057,yellow)
        rod((x,y,.78),(x,y,24),.016,silver)
        box((x,y,.76),.18,.18,.24,iron,b=.023)
        box((x,y,.94),.12,.12,.1,red)
    for z in [-.04,.52]:
        rod((-1.5,s*.71,z),(1.5,s*.71,z),.05,yellow)
        rod((s*1.49,-.7,z),(s*1.49,.7,z),.05,yellow)
    box((s*1.13,.57,.16),.59,.46,.58,iron,b=.076)
    box((s*1.13,.82,.16),.48,.055,.34,white)
    light('Inspection lamp',(s*1.13,.92,.16),(s*2.3,5,2.35),1150,(.65,.88,1),1.04,'SPOT')
plate = box((-.6,-.75,-.21),1.22,.095,.72,yellow,b=.032,name='Lift number plate')
plate_label(plate,'04',-.21,.67,black)
for i in range(8):
    box((.24+i*.16,-.843,-.72),.095,.035,.23,yellow)
attach()
group('05   Coolant leak')
vapor((3,-6.8,-2.9),(6,2.9,2.05),(.64,.83,1),4.8,'Escaping steam')
vapor((-.5,-4.8,-2.4),(4,1.6,1.23),(.63,.8,1),9,'Vent plume')
group('06   Night shift')
light('Edge',(28,4,16),O,22000,(.26,.55,1),12)
light('Work wash',(-10,-12,10),O,6400,(1,.49,.19),7)
light('Hull wash',(14,-16,-6),(10,-2,2),4300,(.38,.64,1),9)
light('Cage rim',(0,-8,-6),(3,-8,0),440,(1,.38,.07),3)
light('Steam backlight',(5,-4,-2),(2,-9,-2),550,(.6,.78,1),2)
cam=camera((0,-21,-1),(6,0,2),32)
def motion(f,t):
    a=ease(t)
    lift.location=(4,-8,.45-8.3*a)
    key(lift,'location',f)
    aim(cam,(1.4-4*a,-20-4*a,-2.1-9.5*a),(5.65,-3,2.3-4.3*a))
    key(cam,'location',f)
    key(cam,'rotation_euler',f)
animate(motion)
save(lift)
