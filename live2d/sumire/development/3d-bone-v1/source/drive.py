from pathlib import Path
import csv, json, math
ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "verification"
RUNTIME = ROOT / "runtime"
NAME = "sumire-3d-bone-v1"
KEYS = (
    (0,0,0,0,0),
    (.18,-4,28,16,8),
    (.36,-8,54,35,36),
    (.55,-11,66,41,62),
    (.76,-12,74,45,86),
    (1,-13,82,42,104),
)
TIMING = ((0,0),(.25,0),(.78,.18),(1.33,.36),(1.88,.76),(2.15,1),
          (2.62,1),(3.15,.52),(3.83,.16),(4.28,0),(4.5,0))
FPS=24

def rotate(x,y,angle):
    c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
    return x*c-y*s,x*s+y*c

def mix(keys,t):
    for (a,*previous),(b,*next_) in zip(keys,keys[1:]):
        if t <= b:
            q=max(0,(t-a)/(b-a))
            return [i+(j-i)*q for i,j in zip(previous,next_)]
    return list(keys[-1][1:])

def main():
    pts={}
    with (VERIFY/"joints.csv").open() as file:
        for item in csv.DictReader(file):
            if item["view"]=="front" and item["x"]:
                pts[item["landmark"]]=(float(item["x"]),float(item["y"]))
    s,e,w=(pts[name] for name in ("shoulder_R","elbow_R","wrist_R"))
    ux,uy=e[0]-s[0],e[1]-s[1]
    fx,fy=w[0]-e[0],w[1]-e[1]
    length=math.hypot(fx,fy)
    writes=[]
    for p,shoulder,elbow,depth,twist in KEYS:
        scale=math.cos(math.radians(depth))
        x,y=rotate(ux,uy,shoulder)
        elbow_x,elbow_y=s[0]+x,s[1]+y
        dx,dy=rotate(fx*scale,fy*scale,shoulder+elbow)
        writes.append((p,*s,elbow_x,elbow_y,elbow_x+dx,elbow_y+dy,
                       length*math.sin(math.radians(depth)),shoulder,elbow,scale,twist))
    with (VERIFY/"palm-bone-keys.csv").open("w",newline="") as file:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(("input","shoulder_x","shoulder_y","elbow_x","elbow_y","wrist_x","wrist_y",
                         "wrist_z_relative_to_elbow","shoulder_angle","elbow_relative_angle",
                         "forearm_projected_scale","forearm_twist"))
        writer.writerows(writes)
    curve=[*TIMING[0]]
    for (a,x),(b,y) in zip(TIMING,TIMING[1:]):
        dt=b-a
        curve.extend((1,round(a+dt/3,7),x,round(b-dt/3,7),y,b,y))
    motion={"Version":3,"Meta":{"Duration":TIMING[-1][0],"Fps":FPS,"Loop":False,
        "AreBeziersRestricted":True,"CurveCount":1,"TotalSegmentCount":len(TIMING)-1,
        "TotalPointCount":1+3*(len(TIMING)-1),"UserDataCount":0,"TotalUserDataSize":0},
        "Curves":[{"Target":"Parameter","Id":"ParamGesturePresent","Segments":curve}]}
    (RUNTIME/"palm-prototype.motion3.json").write_text(json.dumps(motion,indent=2)+"\n",encoding="utf8",newline="\n")
    refs={"Moc":NAME+".moc3","Textures":["texture_0.png"],
          "Motions":{"Present":[{"File":"palm-prototype.motion3.json","FadeInTime":0,"FadeOutTime":0}]}}
    (RUNTIME/(NAME+".model3.json")).write_text(json.dumps({"Version":3,"FileReferences":refs},indent=2)+"\n",encoding="utf8",newline="\n")
    qc=(("ParamAngleY",((0,0),(.75,-10),(1.5,10),(2.25,0))),("ParamAngleZ",((0,0),(.75,6),(1.5,-6),(2.25,0))),
        ("ParamBreath",((0,0),(1.125,1),(2.25,0))))
    curves=[]
    for pid,data in qc:
        segments=[*data[0]]
        for t,v in data[1:]:
            segments.extend((0,t,v))
        curves.append({"Target":"Parameter","Id":pid,"Segments":segments})
    test={"Version":3,"Meta":{"Duration":2.25,"Fps":FPS,"Loop":False,"CurveCount":3,
        "TotalSegmentCount":8,"TotalPointCount":11,"UserDataCount":0,"TotalUserDataSize":0},
        "Curves":curves}
    (VERIFY/"head-neck-chest.motion3.json").write_text(json.dumps(test,indent=2)+"\n",encoding="utf8",newline="\n")

if __name__=="__main__":
    main()
