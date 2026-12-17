import bpy
from math import pi, sin, cos, atan2, sqrt, hypot
from mathutils import Vector as V, Euler
from random import Random
from scene_tools import Stage, key

t=Stage("Shelf to Harbour | Vestvik")
sc=t.scene
sc.unit_settings.scale_length=.035
Z=pi/2
U=Random(574).uniform
M,B,T,O=t.mat,t.box,t.tube,t.oval
white=M("Ivory",(.96,.875,.69),.33)
snow=M("Wadding",(.83,.91,1),.87,texture=24)
black=M("Graphite",(.009,.014,.024),.35)
rubber=M("Rubber",(.016,.018,.021),.62)
chrome=M("Nickel",(.68,.72,.76),.19,.88)
red=M("Cherry",(.76,.012,.01),.21,.33)
green=M("Racing green",(.009,.19,.086),.2,.32)
yellow=M("Sunflower",(.99,.62,.008),.19,.25)
blue=M("Ice blue",(.085,.55,.91),.22,.28)
copper=M("Tangerine",(.9,.13,.016),.23,.27)
plum=M("Damson",(.31,.023,.235),.19,.36)
glass=M("Tint",(.012,.042,.063),.145,.47)
orange=M("Orange track",(1,.17,.018),.34)
gold=M("Brass",(.98,.42,.044),.25,.52)
lamp=M("Headlamps",(1,.78,.39),.18,.1,1.6)
dust=M("Salt",(.55,.47,.32),.88)
wood=M("Birch",(.64,.385,.181),.58,texture=4,stretch=(1,6,2))
card=M("Kraft",(.405,.209,.092),.8,texture=13)
navy=M("Petrol",(.018,.075,.105),.54)
fir=M("Spruce",(.013,.114,.08),.72)
brick=M("Oxide",(.52,.038,.024),.61)
light=M("Honey windows",(1,.4,.07),.2,0,4)
for mat in [red,green,yellow,blue,copper,plum,glass]:
    t.shader(mat).inputs["Coat Weight"].default_value=.6

