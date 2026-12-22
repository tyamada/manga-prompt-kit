"""Audit palm presentation geometry without changing the model or its motion."""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from palm_gesture import PALM_KEYS, PalmPose, angle, bind_arm, smooth
from project_bones import PRESENT

ROOT=Path(__file__).resolve().parents[1]
VERIFY=ROOT/"verification"
BONES=json.loads((VERIFY/"recalibrated-skeleton.json").read_text(encoding="utf-8"))["joints"]
BY_ID={row["id"]:row for row in BONES}
JOINTS=("shoulderR","elbowR","wristR","palmR")
FINGERS=("Thumb","Index","Middle","Ring","Little")


def degrees(vector):
    return math.degrees(angle(vector))%360


def depth(flat, length):
    ratio=min(1,float(flat/length))
    return math.degrees(math.acos(ratio)),math.sqrt(max(0,length**2-flat**2))


def write_csv(name, rows):
    with (VERIFY/name).open("w",newline="",encoding="utf-8") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)


def motion_value(time):
    for (a,x),(b,y) in zip(PRESENT,PRESENT[1:]):
        if time<=b:
            return x+(y-x)*smooth((time-a)/(b-a))
    return PRESENT[-1][1]


def pose_at(p, trajectory):
    # The editor linearly interpolates the generated key grids on this axis.
    return np.array([[np.interp(p,PALM_KEYS,trajectory[:,joint,dim]) for dim in (0,1)]
                     for joint in range(len(JOINTS))])


def measures(points, bind):
    links=np.diff(points,axis=0)
    arms=np.linalg.norm(links[:2],axis=1)
    lengths=np.linalg.norm(np.diff(bind,axis=0)[:2],axis=1)
    magnitudes=[depth(a,l) for a,l in zip(arms,lengths)]
    axes=[degrees(v) for v in links]
    wrist_angle=(axes[2]-axes[1]+180)%360-180
    bend=abs((axes[1]-axes[0]+180)%360-180)
    return (*axes,bend,wrist_angle,*arms,*magnitudes[0],*magnitudes[1])


def validate_csv(trajectory):
    tables={}
    source=ROOT/"source"
    groups={r[0]:tuple(map(int,r[1:])) for r in csv.reader((source/"groups.csv").open())}
    for filename,is_palm in (("projection.csv",False),("palm-projection.csv",True)):
        with (source/filename).open() as f:
            for row in csv.reader(f):
                if row[0] in ("ArmR","HandR","CuffR") and row[1:3]==["2","0"]:
                    p=int(row[3]) if is_palm else 0
                    values=np.asarray(row[(7 if is_palm else 6):],float)
                    n=groups[row[0]][5]
                    tables[row[0],p]=values.reshape(n+1,n+1,2)

    def vertex(name,p,point):
        x,y,w,h,_,n=groups[name]
        u,v=(np.asarray(point)-[x,y])/[w,h]*n
        i,j=int(u),int(v)
        a,b=u-i,v-j
        g=tables[name,p]
        return g[j,i]*(1-a)*(1-b)+g[j,i+1]*a*(1-b)+g[j+1,i]*(1-a)*b+g[j+1,i+1]*a*b

    errors=[]
    for index,points in enumerate(trajectory):
        errors.extend(np.linalg.norm(vertex(group,index,trajectory[0,joint])-points[joint])
                      for group,joint in (("CuffR",2),("HandR",2),("HandR",3)))
    error=max(errors)
    if error>1e-4:
        raise ValueError(f"Unexpected wrist or palm mismatch {error}")
    return error


def records(bind, trajectory):
    header=("upper_screen_deg","forearm_screen_deg","hand_screen_deg","elbow_screen_bend_deg",
            "wrist_screen_signed_bend_deg","upper_screen_length_px","forearm_screen_length_px",
            "upper_effective_abs_pitch_deg","upper_inferred_abs_dz_px",
            "forearm_effective_abs_pitch_deg","forearm_inferred_abs_dz_px")
    key_rows=[("present",*header)]
    frame_rows=[("frame","seconds","present",*header)]
    for p,points in zip(PALM_KEYS,trajectory):
        key_rows.append((p,*(round(v,4) for v in measures(points,bind))))
    for n in range(109):
        p=motion_value(n/24)
        frame_rows.append((n,round(n/24,6),round(p,6),*(round(v,4) for v in measures(pose_at(p,trajectory),bind))))
    write_csv("palm-depth-key-angles.csv",key_rows)
    write_csv("palm-depth-frame-angles.csv",frame_rows)

    rest=[("bone","parent","rest_dx_px","rest_dy_up_px","rest_dz_toward_camera_px",
           "rest_depth_inclination_deg","rest_length_px","basis")]
    for row in BONES:
        name=row["id"]
        if not (name in JOINTS or name.endswith("R") and name.startswith(FINGERS)):
            continue
        parent=row["parent"]
        x,y,z=np.asarray(row["bind_px"])-BY_ID[parent]["bind_px"]
        pitch=math.degrees(math.atan2(z,math.hypot(x,y)))
        rest.append((name,parent,round(x,4),round(y,4),round(z,4),round(pitch,4),
                     row["bone_length_px"],row["basis"]))
    write_csv("palm-depth-bind-bones.csv",rest)


def diagram(core_frame, bind, trajectory):
    # Compare the signed ambiguity in profile to the observed front image.
    ink="#302b38"
    canvas=Image.new("RGB",(900,435),"#f5f3f6")
    pen=ImageDraw.Draw(canvas)
    cropped=Image.open(core_frame).convert("RGB").crop((0,171,225,376))
    canvas.paste(cropped.resize((405,369),Image.Resampling.LANCZOS),(11,40))
    paint=ImageDraw.Draw(canvas)
    paint.text((13,13),"CORE FRONT  |  2.000 s  |  ParamGesturePresent = 1",fill=ink)
    paint.text((450,13),"SIDE VIEW  |  TWO POSSIBLE DEPTH SIGNS",fill=ink)
    points=trajectory[-1]
    front=[(11+x*1.8,40+(y-171)*1.8) for x,y in points]
    paint.line(front,fill="#057b72",width=3)
    for (x,y),label in zip(front,("SHOULDER","ELBOW","WRIST","PALM")):
        paint.ellipse((x-3,y-3,x+3,y+3),fill="#057b72")
        paint.text((x+6,y-15),label,fill="#174e4b")
    center,top=670,119
    paint.line((center,64,center,375),fill="#d4cbd8",width=1)
    paint.text((460,55),"AWAY FROM CAMERA",fill=ink)
    paint.text((730,55),"TOWARD CAMERA",fill=ink)
    paint.text((center+8,top-15),"S",fill=ink)
    links=np.diff(points,axis=0)
    lengths=np.linalg.norm(np.diff(bind,axis=0),axis=1)
    dz=[depth(np.linalg.norm(v),l)[1] for v,l in zip(links[:2],lengths[:2])]
    for sign,color in ((-1,"#875e9e"),(1,"#057b72")):
        path=[(center,top),(center+sign*dz[0]*1.25,top+links[0,1]*1.25),
              (center+sign*sum(dz)*1.25,top+(links[0,1]+links[1,1])*1.25)]
        paint.line(path,fill=color,width=4)
        for (x,y),label in zip(path[1:],("E","W")):
            paint.ellipse((x-3,y-3,x+3,y+3),fill=color)
            paint.text((x+6,y+5),label,fill=color)
    paint.text((450,330),"S shoulder  E elbow  W wrist",fill=ink)
    paint.text((450,350),"Mirrored examples from the same projected lengths.",fill=ink)
    paint.text((450,369),"The hand and fingers have no solved profile in this motion.",fill=ink)
    canvas.save(VERIFY/"palm-depth-front-and-profile.png")


def main():
    bind=bind_arm()
    trajectory=[]
    for p in PALM_KEYS:
        pose=PalmPose(bind,p)
        trajectory.append([bind[0],pose.elbow,pose.wrist,pose.wrist+pose.hand@(bind[3]-bind[2])])
    trajectory=np.asarray(trajectory)
    error=validate_csv(trajectory)
    records(bind,trajectory)
    if len(sys.argv)>1:
        diagram(sys.argv[1],bind,trajectory)
    print(f"Largest wrist/palm projection check error: {error:.8f} px")


if __name__=="__main__":
    main()
