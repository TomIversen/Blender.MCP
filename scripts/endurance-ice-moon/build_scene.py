"""Endurance over an Ice Moon."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from flight_tools import *

scene=start(__file__,'Endurance over an Ice Moon',15,(.003,.005,.012))
pearl=worn('Ivory panels',(.81,.8,.74))
ash=worn('Alloy',(.43,.46,.49))
white=paint('Ceramic',(.79,.82,.86))
graphite=paint('Graphite',(.028,.045,.067))
core=paint('Insulation',(.082,.09,.1))
bronze=paint('Gold foil',(.8,.41,.09),.77)
steel=paint('Docking collars',(.25,.3,.35),.82)
orange=paint('Module index',(.95,.29,.025))
blue=paint('Ion blue',(.08,.47,1),.15,4)
amber=paint('Dock lights',(1,.54,.17),.1,5)
group('01   Ring')
ring=pivot('Endurance')
attach(ring)
glints=[]
for i in range(12):
    a=i*tau/12
    group(f'{i+2:02d}   Module {i+1:02d}')
    attach(ring)
    unit=pivot(f'Sector {i+1:02d}',(11.6*sin(a),0,11.6*cos(a)))
    unit.rotation_euler.y=a
    attach(unit)
    box(O,4.74,4.1,3.28,graphite,b=.42,name='Pressure vessel')
    for s in [-1,1]:
        lathe('Connector',O,s*X,[(2.22,1.34),(2.59,1.28),(2.68,1.04),(3.16,1.04)],steel,20)
        for j in range(4):
            rim(X*s*(2.5+j*.16),X*s,1.13,.17,.09,bronze if j==2 else core)
        for j in [-1,1]:
            rod((s*2.1,j*1.48,1.17),(s*3.51,j*1.48,.81),.12,ash)
            box((s*1.9,j*1.29,0),.94,1.4,3.61,white,b=.16)
            box((s*1.98,j*2.006,.89),.48,.12,.47,orange if i%3==0 else steel)
    for j in range(5):
        box((j*.71-1.42,0,1.67),.67,3.87,.21,pick([white,ash,pearl]),b=.035)
    for j in range(6):
        box((j*.58-1.45,-2.04,-.94),.54,.23,1.05,pick([white,ash,pearl]),b=.04)
    box((0,-2.09,1.16),3.08,.29,.81,pearl,b=.1)
    label(f'{i+1:02d}',(-1,-2.244,1.13),.57,graphite)
    box((.55,-2.246,1.16),1.62,.055,.14,orange if i%4==0 else core)
    for j in range(5):
        glass=paint('Solar reflection',(.065,.13,.2),.42)
        p=shader(glass)
        p.inputs['Emission Color'].default_value=(1,.83,.55,1)
        glints.append((p.inputs['Emission Strength'],a+(j-2)*.048))
        box((j*.54-1.08,-2.094,.16),.42,.15,.54,glass,b=.065,name='Observation window')
        box((j*.54-1.08,-2.08,-.28),.42,.25,.081,ash)
    for j in range(10):
        box((j*.26-1.17,-2.22,-1.1),.12,.05,.46,steel)
    for s in [-1,1]:
        box((2.18*s,-2.01,-1.24),.14,.14,.43,amber if i%2 else blue)
        box((1.64*s,0,-1.64),.44,3.55,.34,ash,b=.07)
    for j in range(i%5+1):
        box((-.6+j*.24,-2.26,.88),.16,.04,.13,bronze)
    if i%3==0:
        for s in [-1,1]:
            rod((s*1.77,-2.09,-1.6),(s*1.77,-2.09,1.5),.079,bronze)
    if i%4==0:
        for s in [-1,1]:
            c=V((s*.89,0,1.56))
            lathe('Attitude thruster',c,Z,[(0,.79),(.62,.53),(1.14,.77)],steel)
            rim(c+Z*1.11,Z,.79,.11,.19,bronze)
            rod(c+Z*1.16,c+Z*1.23,.65,graphite)
            box((s*.87,0,-1.96),.88,2.46,.86,bronze,b=.18)
    elif i%4==1:
        for j in range(7):
            box((0,j*.42-1.26,1.83),2.65,.3,.17,graphite)
        rod((1,0,1.78),(1,0,3.05),.065,white)
        rod((1,0,3),(1,0,3.12),.09,amber)
    elif i%4==2:
        for j in range(3):
            rod((j-.97,-1.75,1.83),(j-.97,1.75,1.83),.31,ash,24)
        rim((0,0,-1.65),-Z,1.12,.29,.63,steel)
        rim((0,0,-2.26),-Z,.95,.14,.15,bronze)
    else:
        box((0,0,1.9),2.15,2.12,.36,bronze,b=.08)
        for s in [-1,1]:
            for j in range(6):
                box((s*.71,0,-1.78-j*.09),1.33,2.8,.053,steel)
attach()
stars(10500)
group('15   Ice crescent')
planet('Glacial satellite',(-20,105,-6.5),15.6,[(.041,.13,.21),(.57,.83,1)],(.23,.57,1.12))
light('Polar sun',(80,95,44),O,8,(.69,.88,1),.052,'SUN')
light('Moon bounce',(-15,-14,-16),O,3800,(.3,.52,1),14)
light('Solar reflection',(16,-19,17),O,7300,(1,.84,.64),9)
light('Sky',(-13,-20,11),O,2100,(.65,.8,1),12)
camera((12,-64,4),O,39)
def motion(f,t):
    ring.rotation_euler.y=t*pi*.75
    key(ring,'rotation_euler',f)
    for val,a in glints:
        val.default_value=.01+26*exp(92*(cos(a+t*pi*.75-1.03)-1))
        key(val,'default_value',f)
animate(motion)
save(ring)
