"""Synthetic visibility study. Run with Python 3.9+ and Pillow 10.1+."""
import argparse
from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from motion import first_hit, project, beat_time, frame_at

STARTS = [(-27, -34, 2), (-9, -34, 2), (9, -34, 2), (27, -34, 2)]
TARGET = (0, 27, 15)
# Local metres. The relay mast itself is excluded from obstruction tests.
BLOCKS = [
    ("west", (-22,-10,0), (-12,-3,12)),
    ("arcade", (-10,2,0), (-2,9,14)),
    ("east", (11,-13,0), (21,-5,11)),
    ("north", (-30,16,0), (-16,25,7)),
    ("court", (15,12,0), (22,23,9)),
    ("dock", (26,1,0), (32,10,6)),
    ("pool", (-31,1,0), (-23,9,4)),
    ("south", (-14,-24,0), (-5,-17,3)),
    ("studio", (23,17,0), (31,27,5)),
]
FPS = 20
W, H = 768, 432
BLUE, ICE, YELLOW, ALERT = '#081531', '#76e7ff', '#ffe461', '#ff705d'
WHITE, FAINT = '#f1fbff', '#92aacc'


def clip(x):
    return min(1., max(0., x))


def smooth(t):
    x = clip(t)
    return x*x*(3-2*x)


def lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def scene(frame):
    # Camera follows a continuous orbit. All positions are projected anew.
    t = frame/FPS
    u = smooth(t/5)
    theta = -.46 + .84*u
    eye = (87*sin(theta), -87*cos(theta), 66-15*u)
    aim = (-22*cos(theta), -1-22*sin(theta), -2)
    camera = project(eye, aim, W*2, H*2, 49-2*u)
    def xy(p):
        x,y,_ = camera(p)
        return x,y
    im = Image.new('RGB',(W*2,H*2),BLUE)
    g = ImageDraw.Draw(im)
    def path(pts,c,w=1):
        g.line([xy(p) for p in pts], fill=c, width=max(1,round(2*w)), joint='curve')
    def text(x,y,s,c,size,anchor='la'):
        g.text((x,y),s,font=ImageFont.load_default(size=2*size),fill=c,anchor=anchor)
    def circle(p,r,c,w=1):
        path([(p[0]+r*cos(i*pi/25),p[1]+r*sin(i*pi/25),p[2]) for i in range(51)],c,w)
    def dot(p,r,c):
        x,y=xy(p)
        g.ellipse((x-r*2,y-r*2,x+r*2,y+r*2),fill=c)
    for y in [-29,-14,-1,11,29]:
        path([(-57,y,0),(54,y,0)],'#122f58',9)
        for j in range(-57,54,4):
            path([(j,y,0),(j+2,y,0)],'#355780',.65)
    for x in [-24,-11,2,9,24,34]:
        path([(x,-46,0),(x,44,0)],'#153358',6)
        path([(x,-46,0),(x,44,0)],'#24496d',.6)
    for r in [8,16,24,32,40,48,56,64]:
        circle((0,27,.1),r,'#25416b',.65)
    for r in range(4):
        circle((0,27,.1),3+r*1.4,'#487ca1')
    path([(0,27,0),TARGET],YELLOW,2)
    hits = [first_hit(p,TARGET,BLOCKS) for p in STARTS]
    states = []
    for n,(a,hit) in enumerate(zip(STARTS,hits)):
        q = smooth((t-.38-n*.5)/1.12)
        states.append(q)
        b = hit[1] if hit else TARGET
        if q:
            path([a,lerp(a,b,q)],'#3778b3',4)
            path([a,lerp(a,b,q)],ICE,1.5)
    # Draw far faces first. This small scene uses nonintersecting boxes.
    faces=[]
    for k,(name,(x,y,z),(X,Y,Z)) in enumerate(BLOCKS):
        h=Z*smooth((t+.33-.03*k)/.81)
        corners=[(x,y,0),(X,y,0),(X,Y,0),(x,Y,0)]
        roof=[(a,b,h) for a,b,_ in corners]
        for j,visible in enumerate([eye[1]<y,eye[0]>X,eye[1]>Y,eye[0]<x]):
            if not visible:
                continue
            m=(j+1)%4
            face=[corners[j],corners[m],roof[m],roof[j]]
            faces.append((face,'#174576' if j%2==0 else '#102c51',False))
        faces.append((roof,'#286198',True))
    def far(face):
        return sum(camera(p)[2] for p in face[0])/4
    for pts,color,top in sorted(faces,key=far,reverse=True):
        g.polygon([xy(p) for p in pts],fill=color)
        path(pts+[pts[0]],'#70a1ca' if top else '#376e9b',.88)
        if not top:
            for k in range(2,int(pts[2][2]),2):
                path([(a,b,k) for a,b,_ in pts[:2]],'#2b5889',.63)
        else:
            center=lerp(pts[0],pts[2],.5)
            roof=[lerp(p,center,.19) for p in pts]
            path(roof+[roof[0]],'#427eb1',.75)
    for n,(a,hit,q) in enumerate(zip(STARTS,hits,states)):
        b=hit[1] if hit else TARGET
        accepted=not hit and q==1
        failed=hit and q==1
        c=ALERT if failed else YELLOW if accepted else ICE
        if q:
            path([a,lerp(a,b,q)],c,2.2 if accepted else 1.4)
            dot(lerp(a,b,q),3,c)
        if failed:
            x,y=xy(b)
            g.line((x-8,y-8,x+8,y+8),fill=ALERT,width=4)
            g.line((x-8,y+8,x+8,y-8),fill=ALERT,width=4)
        circle(a,1.83,c,1.3)
        dot(a,3.1,c)
        x,y=xy(a)
        text(x,y+24,chr(65+n),c,14,'ma')
        if accepted:
            circle(a,2+((t*1.5)%1)*3,YELLOW)
    dot(TARGET,5,YELLOW)
    circle(TARGET,1.7,YELLOW)
    x,y=xy(TARGET)
    text(x,y-17,'T',YELLOW,16,'md')
    g.rectangle((0,0,402,H*2),fill=BLUE)
    text(53,58,'01   /   GEO MOTION',ICE,13)
    text(53,170,'SIGHTLINES',WHITE,23)
    text(48,257,'%02d'%sum(not (hit and q == 1) for hit,q in zip(hits,states)),YELLOW,78)
    text(54,461,'CANDIDATES',FAINT,13)
    for i,(hit,q) in enumerate(zip(hits,states)):
        c=FAINT if q<1 else ALERT if hit else YELLOW
        text(55,544+i*50,chr(65+i),WHITE,14)
        state='CASTING' if q<1 else ('HIT   %.1f m'%hit[2] if hit else 'CLEAR')
        text(118,544+i*50,state,c,14)
    text(55,794,'SYNTHETIC   /   ENU',FAINT,12)
    g.line((0,H*2-2,2*W*t/5,H*2-2),fill=YELLOW,width=4)
    return im.resize((W,H),Image.Resampling.LANCZOS)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    if args.output.exists() or args.output.suffix.lower()!='.gif':
        p.error('choose a new .gif output path')
    count=frame_at(beat_time(10,120),FPS)
    frames=[scene(i).quantize(96,dither=Image.Dither.NONE) for i in range(count)]
    frames[0].save(args.output,save_all=True,append_images=frames[1:],duration=1000//FPS,loop=0)


if __name__=='__main__':
    main()
