"""Draw the dimensioned study sketch from the same plan used by Blender."""

import argparse
import html
import json
import math
import random
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEFAULT_SKETCH = HERE.parents[1] / "scenes" / "room-from-sketch" / "floor-plan-generated.svg"


def draw_plan(plan):
    room = plan["room"]
    width, depth = room["width"], room["depth"]
    x0, x1, y0, y1 = -width/2, width/2, -depth/2, depth/2
    scale = 105
    center_x, center_y = 455, 373
    rng = random.Random(13)
    elements = []

    def point(x,y):
        return center_x + scale*x, center_y - scale*y

    def sketch_line(a,b,color="#3e514d",stroke=2.0,quiet=False):
        ax,ay = point(*a)
        bx,by = point(*b)
        mx,my = (ax+bx)/2+rng.uniform(-1.4,1.4), (ay+by)/2+rng.uniform(-1.4,1.4)
        elements.append(f'<path d="M {ax:.2f},{ay:.2f} Q {mx:.2f},{my:.2f} {bx:.2f},{by:.2f}" fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round"/>')
        if not quiet:
            dx,dy = rng.uniform(-1.4,1.4),rng.uniform(-1.4,1.4)
            elements.append(f'<path d="M {ax+dx:.2f},{ay+dy:.2f} L {bx+dx:.2f},{by+dy:.2f}" stroke="{color}" stroke-width=".55" opacity=".42"/>')

    def label(message, x, y, size=14, color="#425b51", anchor="middle"):
        xx,yy = point(x,y)
        elements.append(f'<text x="{xx:.2f}" y="{yy:.2f}" fill="{color}" text-anchor="{anchor}" font-size="{size}">{html.escape(message)}</text>')

    elements.append('<rect width="910" height="720" fill="#f3eddf"/>')
    elements.append('<path d="M40 110 H870 M40 650 H870" stroke="#d9cdb9" stroke-width="1"/>')
    label(plan["title"].upper(), x0, y1+.86, 29, anchor="start")
    label("FURNITURE LAYOUT STUDY", x0, y1+.54, 13, "#8a6850", "start")

    win,door = plan["window"],plan["door"]
    for a,b in (
        ((x0,y0),(x0,y1)),((x0,y0),(x1,y0)),
        ((x0,y1),(win["start"],y1)),((win["end"],y1),(x1,y1)),
        ((x1,y0),(x1,door["start"])),((x1,door["end"]),(x1,y1)),
    ):
        sketch_line(a,b,stroke=4.5)
    for offset in (-.022,.021):
        sketch_line((win["start"],y1+offset),(win["end"],y1+offset),"#517a83",1.8)
    label("WIDE WINDOW", (win["start"]+win["end"])/2, y1+.14, 12, "#517a83")

    hinge_y, reach = door["end"],door["end"]-door["start"]
    angle = math.radians(door["open_degrees"])
    swing_end = x1+reach*math.sin(angle),hinge_y-reach*math.cos(angle)
    ax,ay = point(x1,door["start"])
    bx,by = point(*swing_end)
    elements.append(f'<path d="M {ax:.2f},{ay:.2f} A {reach*scale:.2f},{reach*scale:.2f} 0 0 1 {bx:.2f},{by:.2f}" stroke="#9b7159" stroke-width="1.8" fill="none" stroke-dasharray="5 4"/>')
    sketch_line((x1,hinge_y),swing_end,"#9b7159",2.5)
    label("ENTRY",x1-.14,hinge_y+.11,11,"#9b7159","end")

    for key, fixture in plan["furniture"].items():
        x,y=fixture["center"]
        w,d=fixture["size"]
        theta=math.radians(fixture["rotation"])
        c,s=math.cos(theta),math.sin(theta)
        corners=[(x+c*u-s*v,y+s*u+c*v) for u,v in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        if key in {"lamp","plant","side_table"}:
            px,py=point(x,y)
            elements.append(f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{w*scale/2:.2f}" ry="{d*scale/2:.2f}" stroke="#aa795d" stroke-width="1.7" fill="none"/>')
        else:
            color="#a78364" if key in {"rug","sofa","lounge_chair"} else "#658078"
            for a,b in zip(corners,corners[1:]+corners[:1]):
                sketch_line(a,b,color,1.6,key=="rug")
        if key=="rug":
            label(fixture["label"],x-.62,y-.93,12,"#9b7159")
        else:
            label(fixture["label"],x,y-.04,11 if w*d<.3 else 13)

    dimension_y=y0-.42
    dimension_x=x0-.50
    sketch_line((x0,dimension_y),(x1,dimension_y),"#7d796d",1.3,True)
    for x in (x0,x1):
        sketch_line((x,dimension_y-.065),(x,dimension_y+.085),"#7d796d",1.3,True)
    label(f"{width:.2f} m",0,dimension_y-.17,15,"#7d796d")
    sketch_line((dimension_x,y0),(dimension_x,y1),"#7d796d",1.3,True)
    for y in (y0,y1):
        sketch_line((dimension_x-.06,y),(dimension_x+.08,y),"#7d796d",1.3,True)
    label(f"{depth:.2f} m",dimension_x-.15,-.03,15,"#7d796d","end")
    label(f"Ceiling height  {room['wall_height']:.2f} m",x1,y0-.83,12,"#8a6850","end")

    return '\n'.join([
        '<svg xmlns="http://www.w3.org/2000/svg" width="910" height="720" viewBox="0 0 910 720" role="img">',
        '<title>Reading room floor-plan sketch</title>',
        '<desc>A dimensioned room with a sofa, table, desk, bookshelf, window and hinged entrance door.</desc>',
        '<g font-family="Georgia, serif">',
        *elements,
        '</g></svg>',
    ])+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path,nargs="?",default=DEFAULT_SKETCH)
    args = parser.parse_args()
    plan=json.loads((HERE/"layout.json").read_text(encoding="utf-8-sig"))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x",encoding="utf-8") as output:
        output.write(draw_plan(plan))
    print(f"Saved floor plan to {args.output}")


if __name__=="__main__":
    main()
