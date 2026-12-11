"""Build shared painted body cels, face registration, and transparent face art."""
import argparse
from bisect import bisect_right
import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage

SIZE=(640,1024)
FPS=30
FEATURES=("EyeR","EyeL","BrowR","BrowL","Mouth")
POSES=("idle",*(f"{family}-{i:02d}" for family in ("bow","shift") for i in range(1,5)))
ORDER={"wave":"Wave","explain":"Explain","bow":"Bow","shift":"Shift"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def image(path):
    with Image.open(path) as source:
        return np.array(source.convert("RGBA"))


def center(box):
    return np.array([(box[0]+box[2])/2,(box[1]+box[3])/2],dtype=float)


def landmarks(parts,name):
    boxes={layer.name:layer.bbox for layer in PSDImage.open(parts/(name+".psd"))}
    nose=center(boxes["Nose"])
    eyes=[center(boxes["Eye_"+side]) for side in ("R","L")]
    # Anchor the mouth to the nose while retaining the drawn horizontal offset.
    mouth=center(boxes["Mouth"])
    mouth[0]=nose[0]+np.clip(mouth[0]-nose[0],-4,4)
    brow=[p+[0,-11] for p in eyes]
    return np.array([*eyes,*brow,mouth,nose])


def smooth(t):
    return t*t*(3-2*t)


def positions(keys,i,points):
    at=bisect_right([key for key,_ in keys],i)-1
    left,a=keys[at]
    if left==i or at==len(keys)-1:
        return points[a].copy()
    right,b=keys[at+1]
    t=smooth((i-left)/(right-left))
    return points[a]+(points[b]-points[a])*t


def gray(arr):
    return cv2.cvtColor(arr[:,:,:3],cv2.COLOR_RGB2GRAY)


def register(raw,expected,anchor_art,anchor_points):
    source,target=gray(anchor_art),gray(raw)
    result=expected.copy()
    for idx,(x,y) in enumerate(expected):
        sx,sy=np.rint(anchor_points[idx]).astype(int)
        tx,ty=np.rint((x,y)).astype(int)
        rx,ry=(13,6) if idx in (0,1) else (8,4)
        search=5 if idx<2 else 4
        template=source[sy-ry:sy+ry+1,sx-rx:sx+rx+1]
        if template.std()<9:
            continue
        window=target[ty-ry-search:ty+ry+search+1,tx-rx-search:tx+rx+search+1]
        values=cv2.matchTemplate(window,template,cv2.TM_CCOEFF_NORMED)
        yy,xx=np.indices(values.shape)
        values-=.018*((xx-search)**2+(yy-search)**2)
        _,confidence,_,(dx,dy)=cv2.minMaxLoc(values)
        if confidence>=.48:
            result[idx]=[tx+dx-search,ty+dy-search]
    result[2:4]=result[:2]+(expected[2:4]-expected[:2])
    # Lock the vertical opening along the nose-to-mouth guide when the
    # adjacent cel has an ambiguous lip/chin response.
    delta=np.clip(result[4]-expected[4],-2.0,2.0)
    result[4]=result[5]+(expected[4]-expected[5])+delta*.45
    return result


def clean_face(raw,points):
    """Remove baked feature lines while retaining the front fringe."""
    x0,x1=245,400
    y0=max(83,int(min(points[:,1]))-39)
    y1=min(292,int(max(points[:,1]))+15)
    tile=raw[y0:y1,x0:x1]
    rgb=tile[:,:,:3].copy()
    yy,xx=np.indices(rgb.shape[:2],dtype=np.float32)
    mask=np.zeros(rgb.shape[:2],np.uint8)
    eye_zone=np.zeros_like(mask)
    for i,(x,y) in enumerate(points[:5]):
        radii=[(17,8),(17,8),(15,5),(15,5),(13,5)][i]
        radial=((xx-(x-x0))/radii[0])**2+((yy-(y-y0))/radii[1])**2
        mask[radial<1]=255
        if i<4:
            eye_zone[radial<1.33]=255
    r,g,b=rgb.astype(np.int16).transpose(2,0,1)
    candidate=(b>r+12)&(r<128)&(g>r-13)&(tile[:,:,3]>100)
    candidate=cv2.morphologyEx(np.uint8(candidate),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    _,labels=cv2.connectedComponents(candidate)
    top=np.unique(labels[:max(4,min(12,labels.shape[0]//4))])
    hair=np.isin(labels,top[top>0])
    fringe=hair&(eye_zone>0)
    # Boundary pixels that are partly hair retain a reserved overlay on top.
    matte=cv2.GaussianBlur(fringe.astype(np.float32),(3,3),.55)
    fringe_sprite=tile.copy()
    fringe_sprite[:,:,3]=np.uint8(np.rint(fringe_sprite[:,:,3]*matte))
    skin=((r>175)&(r>g+11)&(g>b+4)&(mask==0)&~hair).astype(np.float32)
    weights=cv2.GaussianBlur(skin,(0,0),7)
    nearby=cv2.GaussianBlur(rgb.astype(np.float32)*skin[...,None],(0,0),7)
    substitute=nearby/np.maximum(weights[...,None],1e-4)
    stock=np.median(rgb[skin>0],axis=0)
    substitute=np.where(weights[...,None]>.004,substitute,stock)
    weight=cv2.GaussianBlur(mask.astype(np.float32)/255,(3,3),.47)
    weight[hair]=0
    fixed=np.uint8(np.rint(np.clip(rgb+(substitute-rgb)*weight[...,None],0,255)))
    changed=raw.copy()
    changed[y0:y1,x0:x1,:3]=fixed
    return changed,fringe_sprite,(x0,y0)


def make_faces(work):
    S=4
    def paint(name,w,h,draw):
        im=Image.new("RGBA",(w*S,h*S))
        pen=ImageDraw.Draw(im)
        def polygon(seq,color):
            pen.polygon([(round(x*S),round(y*S)) for x,y in seq],fill=color)
        def line(seq,color,width):
            pen.line([(round(x*S),round(y*S)) for x,y in seq],fill=color,width=round(width*S),joint="curve")
        def ellipse(box,color):
            pen.ellipse(tuple(round(x*S) for x in box),fill=color)
        draw(polygon,line,ellipse)
        im.save(work/(name+".png"))

    xs=np.linspace(1,29,38)
    u=(xs-15)/14
    top=8-5.6*(1-u*u)**.78+.42*u
    bottom=8+3.5*(1-u*u)**.77+.42*u
    paint("Sclera",30,15,lambda p,l,e:p([*zip(xs,top),*zip(xs[::-1],bottom[::-1])],(246,238,236,255)))
    def lash(p,l,e):
        l(list(zip(xs,top)),(51,38,52,255),1.45)
        l(list(zip(xs[5:-3],bottom[5:-3])),(120,83,87,232),.57)
        p([(1,8),(1.7,5.8),(4.2,6.1),(5.8,6.9)],(48,37,51,255))
    paint("Lash",30,15,lash)
    def iris(p,l,e):
        e((.4,.3,11.6,11.7),(47,38,67,255))
        e((1.2,1.5,10.8,11.1),(110,91,143,255))
        e((2.2,5.5,9.9,10.6),(156,130,176,255))
        e((3.5,1.6,8.7,9.4),(62,47,90,255))
        e((4.6,2.6,7.9,8.6),(39,33,58,255))
        e((3.0,2.4,5.0,4.1),(251,243,242,245))
        e((8.2,8,9.2,9),(223,208,227,215))
    paint("Iris",12,12,iris)
    def closed(p,l,e):
        xx=np.linspace(2,28,25)
        yy=7+2.05*(1-((xx-15)/13)**2)
        l(list(zip(xx,yy)),(54,39,52,255),1.45)
    paint("Blink",30,15,closed)
    def brow(p,l,e):
        xx=np.linspace(1,23,23)
        yy=4.6-2.1*(1-((xx-12)/11)**2)
        l(list(zip(xx,yy)),(87,60,66,240),1.15)
    paint("Brow",24,7,brow)
    def lip(p,l,e):
        xx=np.linspace(1,19,23)
        yy=3.05-.52*(1-((xx-10)/9)**2)
        l(list(zip(xx,yy)),(113,65,68,255),.90)
    paint("Lip",20,6,lip)
    def mouth(p,l,e):
        xx=np.linspace(1,21,41)
        u=(xx-11)/10
        upper=6-3.85*(1-u*u)**.9+.47*np.exp(-u*u/.09)
        lower=6+6.15*(1-u*u)**.85
        p([*zip(xx,upper),*zip(xx[::-1],lower[::-1])],(110,56,66,255))
        e((6.1,8.2,15.9,11.0),(173,90,103,248))
        l(list(zip(xx,upper)),(98,53,61,255),.9)
    paint("Mouth",22,14,mouth)


def greet(ready,built):
    size=(82,960,640,3)
    light=np.memmap(ready/"greeting-full.rgb",dtype=np.uint8,mode="r",shape=size)
    dark=np.memmap(built/"greeting-black.rgb",dtype=np.uint8,mode="r",shape=size)
    bg=np.array([244,245,248],dtype=np.float32)
    for a,b in zip(light,dark):
        alpha=np.clip(1-np.median((a.astype(np.float32)-b)/bg,axis=2),0,1)
        color=b/np.maximum(alpha[...,None],1/255)
        packed=np.uint8(np.rint(np.clip(np.dstack((color,255*alpha)),0,255)))
        packed[packed[:,:,3]<2]=0
        yield np.array(Image.fromarray(packed[:,20:620]).resize(SIZE,Image.Resampling.LANCZOS))


def studio_sizes(ready):
    manifest=read(ready/"frames.json")
    x0,y0,x1,y1=manifest["crop"]
    prefix="Bow" if (ready/"Bow00.png").exists() else "Shift"
    for cel in manifest["frames"]:
        frame=np.zeros((SIZE[1],SIZE[0],4),np.uint8)
        filename=f"Bow{cel:02d}.png" if prefix=="Bow" else f"Shift{cel:03d}.png"
        frame[y0:y1,x0:x1]=image(ready/filename)
        yield frame


def explaining(ready):
    body=Image.open(ready/"Body.png").convert("RGBA")
    for i in range(85):
        scene=body.copy()
        scene.alpha_composite(Image.open(ready/f"Explain{i:02d}.png").convert("RGBA"),(96,198))
        yield np.array(scene)


def step_motion(ids):
    segments=[0,ids[0]]
    last=0
    for i,v in enumerate(ids[1:],1):
        if ids[i-1]!=v or i==len(ids)-1:
            segments.extend((2,i/FPS,v))
            last+=1
    return {"Version":3,"Meta":{"Duration":(len(ids)-1)/FPS,"Fps":FPS,"Loop":False,
             "AreBeziersRestricted":True,"CurveCount":1,"TotalSegmentCount":last,
             "TotalPointCount":last+1,"UserDataCount":0,"TotalUserDataSize":0,
             "FadeInTime":0,"FadeOutTime":0},
            "Curves":[{"Target":"Parameter","Id":"ParamNagiTrackingFrame","Segments":segments}]}


class AtlasInput:
    def __init__(self,work):
        self.work=work
        self.sprites={}
        self.placements=[]
        self.groups={}

    def add_sprite(self,raw,x,y,frame,tag,order):
        im=Image.fromarray(raw)
        bbox=im.getchannel("A").getbbox()
        if bbox is None:
            return
        im=im.crop(bbox)
        x+=bbox[0]
        y+=bbox[1]
        key=(hashlib.sha256(im.tobytes()).hexdigest(),x,y,im.size,order)
        if key not in self.sprites:
            name=f"{tag}{len(self.sprites):04d}"
            self.sprites[key]=name
            im.save(self.work/(name+".png"),compress_level=3)
            self.groups[name]=[x,y,order,[]]
        name=self.sprites[key]
        self.groups[name][3].append(frame)

    def frame(self,raw,points):
        i=len(self.placements)
        clean,fringe,xy=clean_face(raw,points)
        for lo,hi in ((0,357),(357,646),(646,1024)):
            self.add_sprite(clean[lo:hi],0,lo,i,"Body",100)
        self.add_sprite(fringe,*xy,i,"Fringe",190)
        self.placements.append(points[:5].flatten().tolist())
        return i

    def save(self):
        with (self.work/"sprites.csv").open("w",newline="",encoding="ascii") as out:
            csv.writer(out).writerows((name,x,y,order,*ids) for name,(x,y,order,ids) in self.groups.items())
        with (self.work/"placements.csv").open("w",newline="",encoding="ascii") as out:
            csv.writer(out).writerows(self.placements)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("work","art","parts","greeting","explain","bow","shift"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    templates={name:image(args.art/(name+".png")) for name in POSES}
    points={name:landmarks(args.parts/"psd",name) for name in POSES}
    result=AtlasInput(args.work)
    result.frame(templates["idle"],points["idle"])
    clips={}
    manifest={}
    for key,source,ready in (("wave",greet(args.greeting,args.work),None),
                             ("explain",explaining(args.explain),None),
                             ("bow",studio_sizes(args.bow),args.bow),
                             ("shift",studio_sizes(args.shift),args.shift)):
        keys=read(ready/"frames.json")["keys"] if ready is not None else None
        ids=[]
        previous=None
        saved=0
        for frame,raw in enumerate(source):
            if frame==0:
                baseline=raw
            if np.array_equal(baseline,raw):
                ids.append(0)
            elif previous is not None and np.array_equal(previous,raw):
                ids.append(saved)
            else:
                expected=positions(keys,frame,points) if keys is not None else points["idle"]
                anchor=min(POSES,key=lambda name:float(np.linalg.norm(points[name]-expected))) if keys else "idle"
                fit=register(raw,expected,templates[anchor],points[anchor])
                saved=result.frame(raw,fit)
                ids.append(saved)
            previous=raw
        if ids[0]!=0:
            raise ValueError(f"Motion {key} failed to start at idle")
        ids[-1]=0
        if key in ("bow","shift"):
            for i in range(len(ids)-1,-1,-1):
                if ids[i] not in (0,saved):
                    break
                ids[i]=0
        clips[key]=ids
        (args.work/(key+".motion3.json")).write_text(json.dumps(step_motion(ids),indent=2)+"\n",encoding="utf-8")
    result.save()
    make_faces(args.work)
    manifest["clips"]=clips
    manifest["cel_count"]=len(result.placements)
    (args.work/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
