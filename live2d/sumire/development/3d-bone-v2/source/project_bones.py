"""Recalibrate the new drawing and project the full bone model into Cubism keys."""
from pathlib import Path
import csv
import json
import math

import numpy as np
from palm_gesture import ARM, PALM_GROUPS, PALM_KEYS, PalmPose, bind_arm, motion_views
from arm_controls import CONTROLS, arm_anchors
from finger_cutouts import FINGERS

ROOT=Path(__file__).resolve().parents[1]
VERIFY=ROOT/"verification"
SOURCE=ROOT/"source"
RUN=ROOT/"runtime"
MODEL="sumire-3d-bone-v2"
W=(-1,-.5,0,.5,1)
B=(0,.2,.4,.6,.8,1)
CENTER,FLOOR=256,990
GRID=8
GROUPS={
 "Torso":(151,180,211,254,1), "Belt":(154,379,204,58,1),
 "Throat":(209,147,96,76,1), "Head":(132,0,241,221,1),
 "Skirt":(122,387,270,190,1),
 "ArmR":(80,192,146,264,1), "ArmL":(308,192,137,264,1),
 "CuffR":(79,408,75,61,1), "CuffL":(371,408,70,61,1),
 "HandR":(58,445,73,116,1), "HandL":(382,443,67,119,1),
 "ThighR":(147,441,117,252,1), "ThighL":(252,441,118,253,1),
 "ShinR":(163,634,91,318,1), "ShinL":(252,634,94,318,1),
 "FootR":(179,909,79,90,1), "FootL":(252,909,79,90,1),
}
CURVES={
 "ParamWeightShift":[(0,0),(.45,0),(1.25,-1),(1.7,-1),(2.55,0),(3.35,1),(3.8,1),(4.65,0),(8.5,0)],
 "ParamGestureBow":[(0,0),(4.85,0),(5.55,.53),(6.12,1),(6.62,1),(7.38,.44),(8.12,0),(8.5,0)],
}

RISE=((0,0),(6.27,0),(6.51,1),(7.92,1),(8.12,0),(8.5,0))
PRESENT=((0,0),(.42,0),(1.17,.42),(1.72,1),(2.42,1),(3.04,.46),(3.85,0),(4.5,0))
PRESENT_JOINTS={
    "ParamUpperArmR":((0,0),(.66,0),(1.32,.27),(1.94,.12),(2.48,.12),(3.08,.22),(3.72,0),(4.5,0)),
    "ParamForearmR":((0,0),(.63,0),(1.31,-.43),(1.95,.16),(2.44,.16),(2.91,-.43),(3.72,0),(4.5,0)),
    "ParamWristR":((0,0),(.63,0),(1.36,.36),(1.95,.17),(2.44,.17),(2.88,.31),(3.72,0),(4.5,0)),
    "ParamFingerCurlR":((0,0),(.78,0),(1.18,-.52),(1.78,.05),(2.42,.05),(2.98,-.50),(3.7,0),(4.5,0)),
}
PRESENT_DIGITS={
    "Param"+finger+"BendR":((0,0),(.83,0),(1.14+i*.045,.46),
                           (1.64+i*.035,-.07),(2.41+i*.027,-.07),
                           (2.87+i*.041,.45),(3.59+i*.032,0),(4.5,0))
    for i,finger in enumerate(FINGERS)
}


def json_write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")

def csv_write(path,head,lines):
    with path.open("w",newline="",encoding="utf8") as f:
        writer=csv.writer(f,lineterminator="\n")
        if head:writer.writerow(head)
        writer.writerows(lines)

def rx(a):
    a=math.radians(a)
    c,s=math.cos(a),math.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def rz(a):
    a=math.radians(a)
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def xy(v):
    return np.array([v[0]+CENTER,FLOOR-v[1]])

def coord(x,y,z=0):
    return np.array([x-CENTER,FLOOR-y,z],dtype=float)

def fk(calibrated):
    rest={}
    for node in calibrated:
        rest[node["id"]]=np.array(node["bind_px"])
    return rest

def calibrate():
    arch=json.loads((ROOT/"rig-structure.json").read_text(encoding="utf8"))
    anchors=json.loads((VERIFY/"measured-anchors.json").read_text(encoding="utf8"))
    front=anchors["front"]
    profile=anchors["side"]
    height=FLOOR-front["crown"][1]
    result=[]
    positions={}
    for row in arch["bones"]:
        name=row["id"]
        parent=row["parent"]
        seed=np.array(row["bind"],dtype=float)*height
        z_name=name[:-1]+"L" if name.endswith("R") else name
        found=profile.get(z_name)
        z=(profile["pelvis"][0]-found[0]) if found else seed[2]
        if name=="world":
            pos=np.zeros(3)
        elif name in front:
            pos=coord(*front[name],z)
        elif name.startswith(("footBall","toe")):
            side=name[-1]
            anchor="frontSole"+side
            pos=coord(front[anchor][0],FLOOR-(10 if name.startswith("toe") else 21),
                      (profile["pelvis"][0]-profile["frontSoleL"][0])+(13 if name.startswith("toe") else -8))
        elif parent:
            base=np.array(next(n["bind"] for n in arch["bones"] if n["id"]==parent))*height
            pos=positions[parent]+seed-base
        else:
            pos=seed
        if name.startswith("knee"):
            # Side-view depth uncertainty is resolved with a slight forward bend.
            pos[2]+=19
        positions[name]=pos
        source="front marked + opposite-side depth estimate" if name.endswith("R") and name in front and found else                 "front and profile marked" if name in front and found else "front marked; depth estimated" if name in front else                 "floor/sole registration" if name.startswith(("footBall","toe")) or name=="world" else "provisional local offset"
        if name.startswith("knee"):source+="; forward knee-pole calibration"
        result.append({"id":name,"parent":parent,"bind_px":pos.round(6).tolist(),"basis":source,
                       "bone_length_px":round(float(np.linalg.norm(pos-positions[parent])),6) if parent else 0})
    json_write(VERIFY/"recalibrated-skeleton.json",{"height_px":height,"floor_y":FLOOR,
        "coordinate_conversion":"world [image_x-256,990-image_y,depth toward camera]",
        "joints":result})
    return result,arch,anchors

def knee_ik(h,a,L1,L2,preferred):
    v=a-h;d=float(np.linalg.norm(v))
    if not abs(L1-L2)<d<L1+L2:raise ValueError(f"Unreachable floor target {d} for {L1}+{L2}")
    v=v/d
    axial=(L1*L1-L2*L2+d*d)/(2*d)
    pole=preferred-v*np.dot(preferred,v)
    pole=pole/np.linalg.norm(pole)
    return h+axial*v+math.sqrt(max(0,L1*L1-axial*axial))*pole

def solve(rest,calibrated,w,b):
    posed={}
    config=motion_views()
    keys=np.asarray(config["bow_keys"])
    torso_pitch,arm_back,pelvis_depth=(float(np.interp(b,keys[:,0],column)) for column in keys[:,1:].T)
    shift_depth=config["shift_pelvis_depth_px"][int(w>0)]*abs(w)
    head_r=rz(-5*w)@rx(53*b)
    # Positive pitch sends the hanging arm behind the advancing shoulder.
    arm_r={s:rz(-4*w+sign*10*b)@rx(arm_back) for s,sign in (("R",1),("L",-1))}
    hip_r=rz(-5*w)
    shift=np.array([32*w,-8*abs(w)-20*b,pelvis_depth+shift_depth],float)
    pivot=rest["pelvis"]
    def core(p,t=1):
        rr=rz(-5*w*t)@rx(torso_pitch*t)
        return pivot+shift+rr@(p-pivot)
    for row in calibrated:
        name=row["id"]
        if name=="world":posed[name]=rest[name].copy()
        elif name in {"pelvis","lumbar","chest","neck","head","jaw","eyeR","eyeL"}:
            if name in {"jaw","eyeR","eyeL"}:
                posed[name]=posed["head"]+head_r@(rest[name]-rest["head"])
            elif name=="head":
                posed[name]=posed["neck"]+head_r@(rest[name]-rest["neck"])
            elif name=="pelvis":
                posed[name]=pivot+shift
            else:
                posed[name]=core(rest[name])
        elif name.startswith("clavicle") or name.startswith("shoulder"):
            posed[name]=core(rest[name])
        elif name.startswith("hip"):
            posed[name]=pivot+shift+hip_r@(rest[name]-pivot)
        elif name.startswith("knee"):
            s=name[-1]
            h,k,a=(rest[t+s] for t in ("hip","knee","ankle"))
            if w==0 and b==0:posed[name]=k.copy()
            else:
                v=a-h
                pole=k-h-v*np.dot(k-h,v)/np.dot(v,v)
                posed[name]=knee_ik(posed["hip"+s],a,np.linalg.norm(k-h),np.linalg.norm(a-k),pole)
        elif name.startswith(("ankle","footBall","toe")):
            posed[name]=rest[name].copy()
        else:
            p=row["parent"]
            posed[name]=posed[p]+arm_r[name[-1]]@(rest[name]-rest[p])
    return posed,core,head_r,arm_r,hip_r,shift

def segment_map(v,a,b,p,q,preserve_width=True):
    u=b-a
    length=np.linalg.norm(u)
    uu=u/length
    normal=np.array([-uu[1],uu[0]])
    vv=q-p
    ratio=np.linalg.norm(vv)/length
    dd=vv/np.linalg.norm(vv)
    nn=np.array([-dd[1],dd[0]])
    d=v-a
    return p+dd*np.dot(d,uu)*ratio+nn*np.dot(d,normal)*(1 if preserve_width else ratio)

def smooth(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)

def bow_shoulders(source, projected, b):
    # Keep this correction above the waist and fade it along the sleeve.
    # The torso, collar and shoulders share the same screen-space adjustment.
    influence=b*smooth((401-source[1])/185)
    return projected+np.array([(projected[0]-CENTER)*.22*influence,-27*influence])
def waist_rise(x):
    across=min(1,abs(x-CENTER)/99)
    return 34+19*across*across


def torso_surface(point, core, rest, b):
    x,y=point
    # Chest depth becomes visible as the torso pitches forward.
    fullness=smooth((y-221)/48)*smooth((356-y)/70)*smooth((82-abs(x-CENTER))/45)
    z=rest["chest"][2]+18+24*b*fullness
    q=bow_shoulders(point,xy(core(coord(x,y,z))),b)
    width=smooth((y-220)/39)*smooth((340-y)/63)
    q[0]+=(q[0]-CENTER)*.115*b*width
    q[1]-=b*waist_rise(x)*smooth((y-308)/89)
    return q


def mapping(group,v,rest,posed,core,hr,ar,hip_r,shift,w,b):
    point=np.array(v,dtype=float)
    if group in {"Torso","Throat"}:
        if group=="Throat":
            projected=xy(posed["neck"]+hr@(coord(*point,rest["neck"][2]+20)-rest["neck"]))
            return bow_shoulders(point,projected,b)
        return torso_surface(point,core,rest,b)
    if group=="Head":
        center=xy(rest["head"])
        target=xy(posed["head"])
        d=point-center
        turn=smooth(b)
        scale=1+.23*turn
        roll=rz(-5*w)[:2,:2]
        # The alternate drawing already contains the downward perspective.
        # Use one correction around the registered face for every drawing.
        return target+roll@np.array([d[0]*(1+.19*turn),d[1]*scale])+[0,-39*turn]
    if group in {"Belt","Skirt"}:
        origin=rest["pelvis"]
        p=coord(*point,8)
        t=smooth((point[1]-415)/140) if group=="Skirt" else 0
        q=origin+shift+hip_r@(p-origin)
        side=-abs(w) if point[0]<=CENTER else abs(w)
        q[0]+=-7*w*t
        q[1]+=t*(-3*b+side*2)
        # Match the upper curve of the skirt to the cardigan band.
        # Taper toward a gentler hem curve to keep the skirt over the thighs.
        hem=smooth((point[1]-421)/121) if group=="Skirt" else 0
        across=min(1,abs(point[0]-CENTER)/110)
        hem_rise=7+18*across*across
        q[1]+=b*((1-hem)*waist_rise(point[0])+hem*hem_rise)
        if group=="Skirt":
            q[0]-=(point[0]-CENTER)*.095*b*smooth((472-point[1])/60)
        return xy(q)
    s=group[-1]
    kind=group[:-1]
    if kind=="Foot":return point
    if kind=="Arm":
        a,e,k=(xy(rest[t+s]) for t in ("shoulder","elbow","wrist"))
        p,q,r=(xy(posed[t+s]) for t in ("shoulder","elbow","wrist"))
        u=segment_map(point,a,e,p,q)
        f=segment_map(point,e,k,q,r)
        t=smooth((point[1]-e[1]+21)/42)
        arm=(1-t)*u+t*f
        # Follow the vest at the armhole and hand motion back to the arm
        # bones between the armpit and elbow.
        attached=smooth(b*8)*smooth((355-point[1])/74)
        chest=torso_surface(point,core,rest,b)
        q=bow_shoulders(point,arm,b)*(1-attached)+chest*attached
        # Ease the outer fold across the chest-to-arm transition without
        # pulling the sewn inner edge away from the vest.
        inward=1 if s=="R" else -1
        outside=smooth(inward*(a[0]-point[0])/23)
        y=point[1]
        q[0]+=inward*b*outside*(10*math.exp(-((y-250)/39)**2)-5*math.exp(-((y-311)/26)**2))
        return q
    if kind in {"Hand","Cuff"}:
        a=rest["wrist"+s]
        q=posed["wrist"+s]
        return xy(q+ar[s]@(coord(*point,a[2])-a))
    if kind in {"Thigh","Shin"}:
        bones=("hip","knee") if kind=="Thigh" else ("knee","ankle")
        a,k=(xy(rest[t+s]) for t in bones)
        u,v=(xy(posed[t+s]) for t in bones)
        q=segment_map(point,a,k,u,v)
        if kind=="Thigh":
            # Carry the existing under-hem skin shading with the cloth curve.
            # Keep the knee and the entire lower leg on their original solve.
            across=min(1,abs(point[0]-CENTER)/110)
            q[1]-=b*(7+18*across*across)*smooth((620-point[1])/73)
        # Upper/lower leg positions share the knee. Below the ankle the sock
        # meets the fixed loafers, so the local deformation fades into floor space.
        if kind=="Shin":
            t=smooth((point[1]-875)/55)
            q=q*(1-t)+point*t
        return q
    raise ValueError(group)

def params_at(time):
    vals=[]
    for curve in CURVES.values():
        value=curve[-1][1]
        for (a,x),(b,y) in zip(curve,curve[1:]):
            if time<=b:
                value=x+(y-x)*smooth((time-a)/(b-a))
                break
        vals.append(value)
    return vals

def write_motion(path,motion_curves,duration):
    curves=[]
    for name,knots in motion_curves.items():
        seg=list(knots[0])
        for (t,v),(u,w) in zip(knots,knots[1:]):
            gap=(u-t)/3
            seg.extend([1,round(t+gap,8),v,round(u-gap,8),w,u,w])
        curves.append({"Target":"Parameter","Id":name,"Segments":seg})
    n=sum(len(k)-1 for k in motion_curves.values())
    json_write(path,{"Version":3,"Meta":{"Duration":duration,"Fps":24,"Loop":False,
      "AreBeziersRestricted":True,"CurveCount":len(curves),"TotalSegmentCount":n,"TotalPointCount":len(curves)+3*n,
      "UserDataCount":0,"TotalUserDataSize":0},"Curves":curves})


def motion(refs=True):
    write_motion(RUN/"full-body-acceptance.motion3.json",{**CURVES,"ParamBowRise":RISE},8.5)
    write_motion(RUN/"palm-presentation.motion3.json",{"ParamGesturePresent":PRESENT},4.5)
    write_motion(RUN/"palm-articulation.motion3.json",{"ParamGesturePresent":PRESENT,**PRESENT_JOINTS},4.5)
    write_motion(RUN/"palm-individual-fingers.motion3.json",
                 {"ParamGesturePresent":PRESENT,**PRESENT_JOINTS,**PRESENT_DIGITS},4.5)
    if refs:
        pages=[p.name for p in sorted(RUN.glob("texture_*.png"))]
        if pages:
            json_write(RUN/(MODEL+".model3.json"),{"Version":3,"FileReferences":{"Moc":MODEL+".moc3","Textures":pages,
               "Motions":{"FullBody":[{"File":"full-body-acceptance.motion3.json","FadeInTime":0,"FadeOutTime":0}],
                          "Present":[{"File":"palm-individual-fingers.motion3.json","FadeInTime":0,"FadeOutTime":0}],
                          "PresentArticulated":[{"File":"palm-articulation.motion3.json","FadeInTime":0,"FadeOutTime":0}],
                          "PresentBase":[{"File":"palm-presentation.motion3.json","FadeInTime":0,"FadeOutTime":0}]}}})

def main():
    calibrated,arch,anchors=calibrate()
    rest=fk(calibrated)
    g=[]
    for name,(l,t,w,h,rot) in GROUPS.items():
        g.append((name,l,t,w,h,rot,GRID))
    csv_write(SOURCE/"groups.csv",None,g)
    records=[]
    palm_records=[]
    control_rows=[]
    palm=[PalmPose(bind_arm(),p) for p in PALM_KEYS[1:]]
    palm_bones=[]
    for key,pose in zip(PALM_KEYS,[PalmPose(bind_arm(),0),*palm]):
        points={**dict(zip(ARM,pose.bones_3d)),**pose.posed_fingers()}
        palm_bones.extend((key,name,*v.round(6)) for name,v in points.items())
    csv_write(VERIFY/"palm-motion-bones-3d.csv",("present","joint","screen_x","screen_y","depth_toward_camera_px"),palm_bones)
    for bi,b in enumerate(B):
        for wi,w in enumerate(W):
            posed,core,hr,ar,hip_r,shift=solve(rest,calibrated,w,b)
            def project_arm(group,point):
                return mapping(group,point,rest,posed,core,hr,ar,hip_r,shift,w,b)
            for side in ("R","L"):
                phases=[None,*palm] if side=="R" else [None]
                for pi,phase in enumerate(phases):
                    points=arm_anchors(rest,side,phase,project_arm)
                    for j,(name,point) in enumerate(zip(CONTROLS,points)):
                        # Store both absolute and parent-local anchor positions.
                        local=point if j==0 else point-points[j-1]
                        control_rows.append((name+side,wi,bi,pi,*point.round(6),*local.round(6)))
            for name,l,t,ww,hh,rot,n in g:
                fn=lambda p:mapping(name,p,rest,posed,core,hr,ar,hip_r,shift,w,b)
                points=[fn((l+ww*x/n,t+hh*y/n)) for y in range(n+1) for x in range(n+1)]
                c=fn((l+ww/2,t+hh/2))
                start=fn((l+ww/2,t+hh/2-15))
                end=fn((l+ww/2,t+hh/2+15))
                v=end-start
                angle=math.degrees(math.atan2(v[1],v[0]))-90
                records.append((name,wi,bi,*(round(x,5) for x in c),round(angle,5),
                                *(round(n,5) for point in points for n in point)))
                if name in PALM_GROUPS:
                    for pi,p in enumerate(palm,1):
                        def drive(v):
                            return fn(v)+p.delta(name,v)
                        transformed=[drive((l+ww*x/n,t+hh*y/n)) for y in range(n+1) for x in range(n+1)]
                        # Preserve the existing rotation origin. The presentation's
                        # arm and wrist projections are in the child warp grid.
                        palm_records.append((name,wi,bi,pi,*c.round(5),round(angle,5),
                                             *(round(value,5) for v in transformed for value in v)))
    csv_write(SOURCE/"projection.csv",None,records)
    csv_write(SOURCE/"palm-projection.csv",None,palm_records)
    csv_write(SOURCE/"arm-joint-anchors.csv",None,control_rows)
    rows=[]
    for f in range(205):
        t=f/24;w,b=params_at(t)
        posed,*_=solve(rest,calibrated,w,b)
        for k,world in posed.items():
            x,y=xy(world)
            base=rest[k]
            parent=next(j["parent"] for j in calibrated if j["id"]==k)
            delta=np.linalg.norm(world-posed[parent])-np.linalg.norm(base-rest[parent]) if parent else 0
            rows.append((f,round(t,6),round(w,6),round(b,6),k,round(x,5),round(y,5),round(world[2],5),round(delta,6)))
    csv_write(VERIFY/"bone-projection-frames.csv",("frame","seconds","weight","bow","joint","screen_x","screen_y","z","parent_distance_error_px"),rows)
    motion()

if __name__=="__main__":
    main()
