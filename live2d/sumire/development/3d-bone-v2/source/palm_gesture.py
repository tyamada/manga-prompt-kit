"""Project the right arm and an independently turning palm for the presentation."""
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
PALM_KEYS = (0, .2, .4, .53, .62, .74, .86, 1)
PALM_GROUPS = ("ArmR", "CuffR", "HandR", "ThighR")


@lru_cache
def motion_views():
    return json.loads((ROOT/"source/motion-view-calibration.json").read_text(encoding="utf-8"))


@lru_cache
def skeleton():
    rows=json.loads((ROOT/"verification/recalibrated-skeleton.json").read_text(encoding="utf-8"))["joints"]
    return {row["id"]:np.asarray(row["bind_px"],float) for row in rows}


ARM=("shoulderR","elbowR","wristR","palmR")


def ref_depth(part,value,neutral):
    marks=motion_views()["palm_measurements"]
    return np.interp(value,(0,.60,1),(neutral,*(row[part]["side_depth_px"] for row in marks)))


@lru_cache
def front_palm_reference():
    p=json.loads((ROOT/"art/motion-views/palm-front-landmarks.json").read_text(encoding="utf-8"))
    scale=312/(p["floor"][1]-p["knee"][1])
    return {part:(np.asarray(p[b])-p[a])*scale
            for part,a,b in (("forearm","elbow","wrist"),("hand","wrist","palm"))}


def fit_present_link(previous,value,part):
    # Orthographic cameras share the vertical axis. The right-side view
    # looks along X, while the 45-degree image shows (X + Z) / sqrt(2).
    marks=motion_views()["palm_measurements"]
    hold=smooth((value-.62)/.38)
    near,far=(m[part] for m in marks)
    side,oblique,side_y,oblique_y=(
        near[key]*(1-hold)+far[key]*hold for key in
        ("side_depth_px","oblique_axis_px","side_vertical_px","oblique_vertical_px"))
    frontal=previous[:2]*(1-hold)+front_palm_reference()[part]*hold
    diagonal=1/math.sqrt(2)
    matrix=np.array(((1,0),(0,1),(diagonal,diagonal)))
    weights=np.sqrt([1.15,1,2.25])
    target=np.array([frontal[0],side,oblique])
    x,z=np.linalg.lstsq(matrix*weights[:,None],target*weights,rcond=None)[0]
    y=(frontal[1]-side_y-oblique_y)/3
    desired=np.array([min(-12,x),y,z])
    length=np.linalg.norm(previous)
    desired*=length/np.linalg.norm(desired)
    # Keep the prior route near rest, and fit the two visible gesture keys
    # more strongly for the forearm than for the short palm segment.
    amount=(.78 if part=="forearm" else .54)*smooth((value-.24)/.38)
    blended=previous*(1-amount)+desired*amount
    return blended*length/np.linalg.norm(blended)


def link_3d(screen,neutral_length,neutral_depth,target_depth,amount):
    length=math.hypot(neutral_length,neutral_depth)
    prior=neutral_depth+math.sqrt(max(0,neutral_length**2-float(np.dot(screen,screen))))
    z=float(np.clip(prior*(1-amount)+target_depth*amount,-length*.93,length*.93))
    xy=screen/np.linalg.norm(screen)*math.sqrt(length*length-z*z)
    return np.array([*xy,z])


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
        rest_z=[skeleton()[name][2] for name in ARM]
        upper_z,forearm_z,hand_z=np.diff(rest_z)
        upper=link_3d(projected_link(elbow-shoulder,102,19,reach),
                      np.linalg.norm(elbow-shoulder),upper_z,ref_depth("upper",value,upper_z),.27*reach)
        self.elbow=shoulder+upper[:2]
        forearm=link_3d(projected_link(wrist-elbow,196,49,reach),
                        np.linalg.norm(wrist-elbow),forearm_z,ref_depth("forearm",value,forearm_z),.27*reach)
        # Increase foreshortening when the hand approaches the frame edge.
        # The axis keeps its direction and the unprojected length is retained.
        left=wrist[0]-18*reach
        if self.elbow[0]+forearm[0]<left:
            length=np.linalg.norm(forearm)
            forearm[:2]*=(left-self.elbow[0])/forearm[0]
            forearm[2]=math.sqrt(max(0,length**2-np.dot(forearm[:2],forearm[:2])))
        forearm=fit_present_link(forearm,value,"forearm")
        self.wrist=self.elbow+forearm[:2]
        a=angle(wrist-elbow)
        self.cuff=basis(angle(self.wrist-self.elbow)-a)
        rest=angle(palm-wrist)
        hand_angle=rest+(math.radians(171)-rest)*turning
        palm_offset=palm-wrist
        flat=np.linalg.norm(palm_offset)
        palm_z=hand_z+.5*(ref_depth("hand",value,hand_z)-hand_z)
        projected_length=math.sqrt(flat*flat+hand_z*hand_z-palm_z*palm_z)
        hand_axis=fit_present_link(np.array([projected_length*math.cos(hand_angle),
                                             projected_length*math.sin(hand_angle),palm_z]),value,"hand")
        projected_length=np.linalg.norm(hand_axis[:2])
        palm_z=hand_axis[2]
        # The drawn palm turns through an edge-on pose before showing its front.
        width=1-.49*math.exp(-((value-.62)/.19)**2)*smooth(value/.3)
        self.hand=basis(angle(hand_axis))@np.diag([projected_length/flat,width])@basis(-rest)
        origin=np.array([shoulder[0],shoulder[1],rest_z[0]])
        self.bones_3d=np.array([origin,origin+upper,origin+upper+forearm,
                                origin+upper+forearm+np.array([*(self.hand@palm_offset),palm_z])])
        self.palm_roll=math.radians(75*turning)

    def posed_fingers(self):
        # Carry the calibrated finger chain with the palm, preserving bind
        # lengths. The profile drawing cannot resolve individual finger bends.
        nodes=skeleton()
        rest_wrist=nodes["wristR"]*[1,-1,1]
        raw_axis=(nodes["palmR"]-nodes["wristR"])*[1,-1,1]
        posed_axis=self.bones_3d[3]-self.bones_3d[2]
        def frame(v,roll):
            unit=v/np.linalg.norm(v)
            normal=np.cross(unit,[0,0,1])
            normal/=np.linalg.norm(normal)
            up=np.cross(unit,normal)
            return np.column_stack((unit,normal*math.cos(roll)+up*math.sin(roll),
                                    up*math.cos(roll)-normal*math.sin(roll)))
        carry=frame(posed_axis,self.palm_roll)@frame(raw_axis,0).T
        return {name:self.bones_3d[2]+carry@(p*[1,-1,1]-rest_wrist)
                for name,p in nodes.items() if name.endswith("R")
                and name.startswith(("Thumb","Index","Middle","Ring","Little"))}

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
