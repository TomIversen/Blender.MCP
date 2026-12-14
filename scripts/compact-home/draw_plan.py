from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from math import cos,sin,tau
S=2
im=Image.new('RGB',(1280*S,1610*S),'#faf9f5')
d=ImageDraw.Draw(im)
ink='#20383c'; muted='#426563'; wood='#ebd8bb'; edge='#917e64'; paper='#fffdf7'; blue='#dcecef'
def p(x,y):return (round((140+x*100)*S),round((199+y*100)*S))
def box(x,y,w,h,c,o=None,r=0):
 d.rounded_rectangle([p(x,y),p(x+w,y+h)],radius=int(r*100*S),fill=c,outline=o,width=2*S)
def line(x,y,X,Y,c=ink,w=2):d.line([p(x,y),p(X,Y)],fill=c,width=w*S)
def txt(x,y,s,n=18,c=ink,b=False,a='mm'):
 font=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),n*S)
 d.text(p(x,y),s,c,font,anchor=a)
def label(x,y,name,area):
 txt(x,y,name,18,ink,True);txt(x,y+.24,area,16,muted)
def door(x,y,r=.84):
 line(x,y,x,y-r)
 d.arc([p(x-r,y-r),p(x+r,y+r)],270,360,muted,2*S)
def win(x,y,w,h):
 box(x,y,w,h,'#c2e1e5',muted)
 if w>h:line(x,y+h/2,x+w,y+h/2,muted,1)
 else:line(x+w/2,y,x+w/2,y+h,muted,1)
txt(-.25,-1.5,'Compact home  /  70 m²',37,ink,True,'lm')
txt(10.25,-1.47,'01    /    TWO BEDROOMS',16,muted,True,'rm')
for a,b,s in [(0,3.4,'3.40'),(3.5,6.1,'2.60'),(6.2,7.9,'1.70'),(8,10,'2.00')]:
 line(a,-.59,b,-.59,muted,1)
 for x in (a,b):line(x,-.66,x,-.52,muted,1)
 txt((a+b)/2,-.82,s,17)
box(-.24,-.24,10.48,7.48,ink)
box(0,0,10,7,'#f5ebdb')
box(0,0,6.1,3.25,'#e7ede3')
box(8,0,2,3.25,blue)
for x in [3.4,6.1,7.9]:box(x,0,.1,3.25,ink)
for x,w in [(0,2.39),(3.23,.44),(4.51,1.69),(7.9,2.1)]:box(x,3.25,w,.1,ink)
for x in [2.39,3.67]:door(x,3.25)
box(3.44,6.99,.92,.26,'#f5ebdb')

box(7.89,2.26,.12,.87,blue)
line(7.95,1.33,7.95,2.33,"#adc8bd",5)
win(.79,-.24,1.8,.24);win(4.02,-.24,1.53,.24);win(10,1.029,.24,1)
win(-.24,4.09,.24,1.85);win(.53,7,2.61,.24);win(4.39,7,2.45,.24);win(10,4.36,.24,1.41)
for mid in (7.789,9.109,9.599):win(mid-.18,7,.36,.24)
for x,w in [(.59,1.6),(5.05,.95)]:
 box(x,.09,w,2.0,paper,muted,.06)
 box(x+.11,.16,w-.22,.35,'#e8ebe3',muted,.05)
 box(x,.58,w,1.51,'#bed5cb',muted,.05)
 line(x,.78,x+w,.78,muted)
box(2.8,.13,.6,1.95,wood,edge)
box(3.5,.12,.6,1.48,wood,edge)
box(7.3,.16,.6,1.83,wood,edge)
label(1.27,2.61,'Bedroom 1','11.1 m²')
label(5.23,2.61,'Bedroom 2','8.5 m²')
label(6.87,1.57,'Hall','5.5 m²')
box(8,0,.95,.95,paper,muted)
line(8,0,8.95,.95,muted,1);line(8.95,0,8,.95,muted,1)
box(9.445,2.38,.55,.82,paper,muted,.07);box(9.50,2.475,.36,.63,blue,muted,.1)
box(9.32,1.27,.64,.42,paper,muted,.2)
box(9.145,.015,.69,.65,paper,muted)
txt(9.49,.34,'WM',14)
label(8.92,2.01,'Bath','6.5 m²')
box(.46,4.12,3.15,2.42,'#e2daca',None,.07)
box(.61,6.04,2.81,.88,'#adc8bd',muted,.1)
for x in [.77,1.61,2.45]:box(x,6.1,.8,.59,'#c6dad1',muted,.06)
box(1.32,5.07,1.37,.6,wood,edge,.19)
box(.62,3.35,1.66,.32,wood,edge)
label(2,4.35,'Living room','')
for x in [4.87,5.57,6.27]:
 for y in [4.65,5.86]:box(x,y,.45,.45,'#c6dad1',muted,.1)
box(4.77,5.03,2.08,.9,wood,edge,.12)
txt(5.22,5.48,'Dining',17)
txt(6.44,5.48,'Ceiling fan',13,muted,True)
for i in range(3):
 a=.48+i*tau/3
 blade=[(.035,-.025),(.18,-.05),(.28,-.03),(.3,.045),(.23,.067),(.035,.021)]
 d.polygon([p(5.81+x*cos(a)-y*sin(a),5.48+x*sin(a)+y*cos(a)) for x,y in blade],fill=muted)
box(5.733,5.403,.154,.154,ink,paper,.077)
for i in range(6):box(9.38,3.35+.605*i,.62,.605,wood,edge)
for i in range(3):box(7.52+.62*i,6.38,.62,.62,wood,edge)
box(9.45,4.64,.47,.73,paper,muted,.06)
box(8.19,6.44,.53,.51,ink)
for x in [8.32,8.57]:
 for y in [6.57,6.81]:box(x-.073,y-.073,.146,.146,ink,paper,.07)
box(8.066,6.41,.77,.52,ink,paper,.035)
txt(8.45,6.67,'Hood',14,paper,True)
txt(8.36,5.53,'Kitchen',17,ink,True)
txt(5.94,4.08,'Open living area   /   36.5 m²',18,ink,True)
for a,b,s in [(0,3.25,'3.25'),(3.35,7,'3.65')]:
 line(-.56,a,-.56,b,muted,1)
 for y in [a,b]:line(-.63,y,-.49,y,muted,1)
 txt(-.91,(a+b)/2,s,17)
# Overhead air conditioners, shown at their wall positions.
ac_color='#126560'
for x,w in [(1.69,.87),(4.785,.78)]:
 box(x-w/2,0,w,.22,ac_color,paper,.045)
 txt(x,.11,'AC',14,paper,True)
box(0,4.488,.22,1.053,ac_color,paper,.045)
txt(.11,4.94,'A',13,paper,True)
txt(.11,5.09,'C',13,paper,True)
txt(9.97,-.397,'AC = wall-mounted air conditioner',14,ac_color,True,'rm')
door(3.49,7,.86)
# Terrace and the unobstructed stair.
box(-.1,7.24,8,3.2,'#f0dfc6',edge)
for j in range(1,24):
 y=7.24+3.2*j/24
 line(-.1,y,7.9,y,'#e1cdb1',1)
for i in range(7):
 box(2.86,10.44+.32*i,2.08,.32,wood,edge)
 txt(3.9,10.6+.32*i,str(7-i),14,muted,True)
for x in [2.89,4.91]:line(x,10.44,x,12.68,ink,6)
txt(5.29,11.47,'7 treads',17,ink,True,'lm')
txt(5.29,11.74,'Deck 1.20 m above grade',16,muted,False,'lm')
line(-.06,7.54,-.06,10.18,ac_color,7)
txt(-.17,8.92,'Trellis',15,ac_color,True,'rm')
for x in [.043,7.757]:line(x,7.35,x,10.327,ink,6)
for a,b in [(.043,2.788),(5.012,7.757)]:
 line(a,10.327,b,10.327,ink,6)
 for x in [a,b]:box(x-.072,10.255,.144,.144,ink)
box(.08,7.73,.77,2.37,wood,edge,.045)
for i in range(3):box(.14,7.81+.74*i,.66,.715,paper,edge,.064)
box(1.1,8.43,.95,.95,wood,edge,.475)
for y in [8.13,9.75]:box(2.22,y-.25,.5,.5,'#adc8bd',muted,.052)
box(5.06,8.4,2.05,.91,wood,edge,.04)
for y in [8.04,9.67]:box(5.11,y-.2,1.95,.4,wood,edge,.022)
box(2.87,8.48,2.06,.8,'#f8efdf',None,.09)
label(3.9,8.74,'Roofed terrace','8.00 × 3.20 m')
txt(8.93,8.65,'Low railing',16,ink,True)
line(7.76,8.85,9.3,8.85,muted,1)
txt(8.93,9.06,'0.69 m high',15,muted)
line(0,13.09,10,13.09,muted,1)
for x in [0,10]:line(x,13.02,x,13.16,muted,1)
box(4.34,12.92,1.32,.35,'#faf9f5')
txt(5,13.09,'10.00 m',19,ink,True)
txt(-.23,13.57,'Inside dimensions   10.00 × 7.00 m     /     Room areas exclude partitions.',17,muted,False,'lm')
txt(10.23,13.57,'CONCEPT PLAN',16,muted,True,'rm')
im.save(Path(__file__).resolve().parents[2] / 'scenes' / 'compact-home' / 'compact-home-70m2.png')
