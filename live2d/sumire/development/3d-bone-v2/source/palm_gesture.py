"""Project the right arm and an independently turning palm for the presentation."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
PALM_KEYS = (0, .2, .4, .53, .62, .74, .86, 1)
PALM_GROUPS = ("ArmR", "CuffR", "HandR", "ThighR")


def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)


def bind_arm():
    front=json.loads((ROOT/"verification/measured-anchors.json").read_text(encoding="utf-8"))["front"]
    return np.array([front[k] for k in ("shoulderR","elbowR","wristR","palmR")],float)


def angle(vec):
    return math.atan2(vec[1],vec[0])


def basis(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s],[s,c]])


def projected_link(bind, target_angle, pitch, t):
    a=angle(bind)
    new_angle=a+(math.radians(target_angle)-a)*t
    length=np.linalg.norm(bind)
    flat=length*math.cos(math.radians(pitch)*t)
    return flat*np.array([math.cos(new_angle),math.sin(new_angle)])


class PalmPose:
    def __init__(self, bind, value):
        self.bind=bind
        self.value=value
        reach=smooth(value/.8)
        turning=smooth((value-.21)/.79)
        shoulder,elbow,wrist,palm=bind
        self.elbow=shoulder+projected_link(elbow-shoulder,102,19,reach)
        forearm=projected_link(wrist-elbow,196,49,reach)
        # Increase foreshortening when the hand approaches the frame edge.
        # The axis keeps its direction and the unprojected length is retained.
        left=wrist[0]-18*reach
        if self.elbow[0]+forearm[0]<left:
            forearm*=(left-self.elbow[0])/forearm[0]
        self.wrist=self.elbow+forearm
        a=angle(wrist-elbow)
        self.cuff=basis(angle(self.wrist-self.elbow)-a)
        rest=angle(palm-wrist)
        hand=basis(rest+(math.radians(171)-rest)*turning)
        # The drawn palm turns through an edge-on pose before showing its front.
        width=1-.49*math.exp(-((value-.62)/.19)**2)*smooth(value/.3)
        self.hand=hand@np.diag([1,width])@basis(-rest)

    def transform_sleeve(self, point, a, b, p, q):
        old=b-a
        new=q-p
        return p+basis(angle(new))@np.diag([np.linalg.norm(new)/np.linalg.norm(old),1])@basis(-angle(old))@(point-a)

    def delta(self, group, point):
        point=np.asarray(point,float)
        s,e,w,_=self.bind
        if group=="ArmR":
            upper=self.transform_sleeve(point,s,e,s,self.elbow)
            lower=self.transform_sleeve(point,e,w,self.elbow,self.wrist)
            blend_radius=31+9*smooth(self.value/.7)
            blend=smooth((point[1]-e[1]+blend_radius)/(2*blend_radius))
            p=upper*(1-blend)+lower*blend
            p=point+(p-point)*smooth((point[1]-s[1]+2)/66)
        elif group=="ThighR":
            # Tuck the old underpaint into the skirt when the sleeve lifts
            # off the hip. This fades out above the existing leg silhouette.
            p=point+np.array([10*smooth(self.value/.4)*smooth((510-point[1])/48),0])
        else:
            matrix=self.cuff if group=="CuffR" else self.hand
            p=self.wrist+matrix@(point-w)
        return p-point


def palm_plate():
    source=Image.open(ROOT/"art/palm-present-raw.png").convert("RGBA")
    mask=Image.new("L",source.size)
    # Palm and skin up to the inside of the cuff on the full-body drawing.
    ImageDraw.Draw(mask).polygon([(23,604),(21,622),(35,628),(67,635),(106,634),
        (144,626),(185,621),(193,610),(193,588),(184,578),(167,572),
        (141,551),(77,549),(73,568),(117,574),(80,588),(48,595)],fill=255)
    a=np.asarray(source)
    # Keep skin and its linework; remove the neutral background around fingers.
    r,g,b=a[:,:,:3].astype(np.int16).transpose(2,0,1)
    chroma=(r-b-13)*14
    dark=(183-np.maximum(np.maximum(r,g),b))*7
    coverage=Image.fromarray(np.clip(np.maximum(chroma,dark),0,255).astype(np.uint8))
    coverage=ImageChops.multiply(mask,coverage)
    # Close holes in the dark linework without closing the finger valleys.
    solid=coverage.point(lambda a: 255 if a>=116 else 0)
    solid=solid.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    source.putalpha(ImageChops.lighter(coverage,solid))
    bind=bind_arm()
    at=PalmPose(bind,1)
    m=at.hand/.42
    offset=np.array([185,600])-m@bind[2]
    return source.transform((512,1024),Image.Transform.AFFINE,
        (m[0,0],m[0,1],offset[0],m[1,0],m[1,1],offset[1]),Image.Resampling.BICUBIC)
