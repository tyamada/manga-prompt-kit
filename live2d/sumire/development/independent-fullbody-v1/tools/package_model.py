"""Package the fresh model and build matched new/v14 comparison motions."""
import argparse
import copy
import json
import math
from pathlib import Path
import re
import shutil
import uuid
import wave
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parents[1]
NAME = "sumire-independent-fullbody-v1"
OLDNAME = "sumire-illustration-v14"
PRIOR = HERE.parent/"illustration-fullbody-v14"/"runtime"/OLDNAME
SHOW = HERE.parent/"illustration-fullbody-v14-motion-showcase"
FPS = 24
BREATH_PERIOD = 4.5
BREATH_FILE = "breathing.motion3.json"
WEIGHT_INSERT = 4.5
ACTIONS = {
    "wave": ("GreetingWave",3.322,6.798),
    "palm": ("PresentPalm",7.278,11.0686667),
    "bow": ("PoliteBow",14.1316667,16.9866667),
    "weight": ("WeightShift",17.12,21.38),
}
AXIS = "ParamSumireGesture"
ANGLE = "ParamAngleX"
ONSET_FACE = 17.0466667
CUT = 17
DURATION = math.ceil((21.766667+WEIGHT_INSERT)*FPS)/FPS
TURN=[(0,0),(.25,0),(.95,-25),(1.25,-25),(1.9,0),(2.65,25),(2.95,25),(3.75,0),(4.4,0)]

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def dump(p,value,compact=False):
    p.write_text(json.dumps(value,ensure_ascii=False,
                            **({"separators":(",",":")} if compact else {"indent":2}))+"\n",encoding="utf-8")

def sample(points,t,smooth=False):
    if t<=points[0][0]:
        return points[0][1]
    for (a,x),(b,y) in zip(points,points[1:]):
        if t<=b:
            u=(t-a)/(b-a)
            if smooth:
                u=u*u*(3-2*u)
            return x+(y-x)*u
    return points[-1][1]

def previous_samples():
    curves={}
    for curve in read(SHOW/"sumire-v14-motion-showcase.motion3.json")["Curves"]:
        s=curve["Segments"]
        assert all(t==0 for t in s[2::3])
        curves[curve["Id"]]=[(s[0],s[1]),*zip(s[3::3],s[4::3])]
    return curves

def make_motion(path, tracks, duration, continuous=(), *, loop=False):
    num=round(duration*FPS)
    times=[i/FPS for i in range(num+1)]
    curves=[]
    seg_count=0
    for id,func in tracks.items():
        values=[round(func(t),6) for t in times]
        points=[0,values[0]]
        for i,v in enumerate(values[1:],1):
            if i==num or v!=values[i-1] or v!=values[i+1]:
                segment=0
                if id==AXIS and not any(lo<=points[-1]<=hi and lo<=v<=hi for lo,hi in continuous):
                    segment=2
                points.extend((segment,round(times[i],6),v))
        curves.append(dict(Target="Parameter",Id=id,Segments=points))
        seg_count+=(len(points)-2)//3
    data=dict(Version=3,Meta=dict(Duration=duration,Fps=FPS,Loop=loop,AreBeziersRestricted=True,
              CurveCount=len(curves),TotalSegmentCount=seg_count,TotalPointCount=seg_count+len(curves),
              UserDataCount=0,TotalUserDataSize=0,FadeInTime=0,FadeOutTime=0),Curves=curves)
    dump(path,data,True)

def gesture_at(stage,s,e,t,action):
    if t<s or t>e:
        return 0
    keys=stage["keys"]
    p=(t-s)/(e-s)
    anchors=[(0,stage["start"]),(.08,keys[0])]
    if action=="wave":
        anchors.extend(zip((.30,.47,.68,.84),(keys[1],keys[2],keys[2],keys[3])))
    elif action=="palm":
        # Spend enough frames on bringing the hand in front of the waist.
        anchors=[(0,stage["start"]),(.22,keys[0]),(.37,keys[1]),
                 (.54,keys[2]),(.63,keys[2]),(.81,keys[3])]
    elif action=="bow":
        # Begin recovery during the silent bow and distribute the last
        # transition across the approach to the already established endpoint.
        anchors=[(0,stage["start"]),(.08,keys[0]),(.24,keys[1]),(.42,keys[2]),
                 (.50,keys[2]),(.70,keys[3])]
    elif len(keys)==4:
        anchors.extend(zip((.33,.50,.78),keys[1:]))
    else:
        anchors.extend(zip((.20,.34,.56,.73,.90),keys[1:]))
    anchors.append((1,stage["end"]))
    value=sample(anchors,p)
    return value if action in ("wave","palm") else round(value)

def wrist(s,e,t):
    p=(t-s)/(e-s)
    return sample([(.47,0),(.52,-.85),(.59,.85),(.64,-.55),(.68,0)],p,True)

def hotkey_config(names):
    cfg=read(PRIOR/(OLDNAME+".vtube.json"))
    cfg.update(Name=NAME,ModelID=uuid.uuid5(uuid.NAMESPACE_URL,NAME).hex)
    cfg["FileReferences"].update(Model=NAME+".model3.json",Icon="",IdleAnimation=BREATH_FILE,
                                 IdleAnimationWhenTrackingLost="")
    keep={"ParamAngleX","ParamMouthOpenY","ParamEyeLOpen","ParamEyeROpen"}
    cfg["ParameterSettings"]=[p for p in cfg["ParameterSettings"] if p["OutputLive2D"] in keep]
    for p in cfg["ParameterSettings"]:
        if p["OutputLive2D"]==ANGLE:
            p.update(OutputRangeLower=-25,OutputRangeUpper=25)
    prototype=next(h for h in cfg["Hotkeys"] if h["Name"]=="GreetingWave")
    cfg["Hotkeys"]=[]
    for name,file in names.items():
        k=copy.deepcopy(prototype)
        k.update(HotkeyID=uuid.uuid5(uuid.NAMESPACE_URL,NAME+"/"+name).hex,Name=name,
                 File=file,Triggers=[],StopsOnLastFrame=False,FadeSecondsAmount=0.0)
        cfg["Hotkeys"].append(k)
    for key in ("ArtMeshDetails","ParameterCustomization","SavedActiveExpressions"):
        if key in cfg:
            cfg[key]=[] if isinstance(cfg[key],list) else {}
    cfg["ModelFolder"]=""
    assert not re.search(r"[A-Za-z]:[\\/]|authenticationToken",json.dumps(cfg),re.I)
    return cfg

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("build",type=Path)
    ap.add_argument("audio",type=Path,help="Unmuxed local WAV used for the published v14 introduction")
    args=ap.parse_args()
    export=args.build/"export"
    parts=args.build/"parts"
    runtime=HERE/"runtime"/NAME
    atlas=runtime/(NAME+".2048")
    motion=runtime/"motions"
    preview=HERE/"preview"
    for folder in (atlas,motion,preview):
        folder.mkdir(parents=True,exist_ok=True)
    shutil.copy2(export/(NAME+".cmo3"),HERE/"source")
    for suffix in (".moc3",".cdi3.json"):
        shutil.copy2(export/(NAME+suffix),runtime)
    textures=[]
    for source in sorted(export.glob("texture_*.png")):
        shutil.copy2(source,atlas)
        textures.append(atlas.name+"/"+source.name)
    assert textures
    texture_files={Path(name).name for name in textures}
    for older in atlas.iterdir():
        if older.is_file() and re.fullmatch(r"texture_\d+\.png",older.name) and older.name not in texture_files:
            older.unlink()
    ranges=read(parts/"gesture-ranges.json")
    continuous=tuple((ranges[k]["start"],ranges[k]["end"]) for k in ("wave","palm"))
    old=previous_samples()
    def elapsed(t):
        return t if t<CUT else t-WEIGHT_INSERT if t>=CUT+WEIGHT_INSERT else CUT
    def control(id,t,default=0):
        return sample(old.get(id,[(0,default)]),elapsed(t))
    def face(t):
        return sample(TURN,t-(ONSET_FACE+WEIGHT_INSERT),True)
    def mouth(t):
        return 0 if CUT<=t<CUT+WEIGHT_INSERT else control("ParamMouthOpenY",t)
    def body(t):
        return max(gesture_at(ranges[k],a,b,t,k) for k,(_,a,b) in ACTIONS.items())
    fresh={AXIS:body,ANGLE:face,"ParamMouthOpenY":mouth,
           "ParamSumireWave":lambda t:wrist(*ACTIONS["wave"][1:],t)}
    for id in ("ParamEyeLOpen","ParamEyeROpen"):
        fresh[id]=(lambda t,id=id:1 if t<.16 or t>=DURATION-.18 or body(t)
                   or abs(face(t))>5.8 else control(id,t,1))
    base={id:(lambda t,id=id:control(id,t)) for id in old if id!="ParamAngleX"}
    base[ANGLE]=face
    base["ParamMouthOpenY"]=mouth
    base["ParamBodyAngleZ"]=(lambda t:sample([(17.12,0),(18.28,4),(19.19,0),
        (20.25,-4),(21.38,0)],t,True) if CUT<=t<CUT+WEIGHT_INSERT else control("ParamBodyAngleZ",t))
    for id in ("ParamEyeLOpen","ParamEyeROpen"):
        base[id]=(lambda t,id=id:1 if CUT<=t<CUT+WEIGHT_INSERT else control(id,t,1))
    names={}
    for k,(label,_,_) in ACTIONS.items():
        stage=ranges[k]
        total=4.4 if k=="weight" else 3.7
        path=motion/(k+".motion3.json")
        tracks={AXIS:lambda t:gesture_at(stage,.16,total-.2,t,k),ANGLE:lambda _:0}
        if k=="wave":
            tracks["ParamSumireWave"]=lambda t:wrist(.16,total-.2,t)
        make_motion(path,tracks,math.ceil(total*FPS)/FPS,continuous)
        names[label]=path.name
    path=motion/"face-return.motion3.json"
    make_motion(path,{AXIS:lambda _:0,ANGLE:lambda t:sample(TURN,t,True)},4.5)
    names["AngleReturn"]=path.name
    path=motion/"full-showcase.motion3.json"
    make_motion(path,fresh,DURATION,continuous)
    names["FullShowcase"]=path.name
    make_motion(motion/BREATH_FILE,
                {"ParamBreath":lambda t:(1-math.cos(math.tau*t/BREATH_PERIOD))/2},
                BREATH_PERIOD,loop=True)
    make_motion(args.build/"v14-comparison.motion3.json",base,DURATION)
    model=dict(Version=3,FileReferences=dict(Moc=NAME+".moc3",Textures=textures,DisplayInfo=NAME+".cdi3.json",
        Motions={n:[dict(File="motions/"+f,FadeInTime=0,FadeOutTime=0)] for n,f in names.items()}),
        Groups=[dict(Target="Parameter",Name="EyeBlink",Ids=["ParamEyeLOpen","ParamEyeROpen"]),
                dict(Target="Parameter",Name="LipSync",Ids=["ParamMouthOpenY"])])
    model["FileReferences"]["Motions"]["Idle"]=[dict(File="motions/"+BREATH_FILE,FadeInTime=0,FadeOutTime=0)]
    dump(runtime/(NAME+".model3.json"),model)
    dump(runtime/(NAME+".vtube.json"),hotkey_config(names))
    shutil.copy2(HERE/"LICENSE.md",runtime)
    for f in ("cels.tsv","contacts.json","parameters.tsv","gesture-ranges.json","layers.tsv","clipping.tsv"):
        shutil.copy2(parts/f,HERE/"verification")
    with wave.open(str(args.audio),"rb") as inp:
        frames=inp.readframes(inp.getnframes())
        params=inp.getparams()
        n=params.framerate*params.sampwidth*params.nchannels
        offset=round(n*CUT)
        edited=frames[:offset]+bytes(round(n*WEIGHT_INSERT))+frames[offset:]
    with wave.open(str(args.build/"comparison.wav"),"wb") as out:
        out.setparams(params)
        out.writeframes(edited)
    with ZipFile(HERE/(NAME+"-sdk50.zip"),"w",compression=ZIP_DEFLATED,compresslevel=4) as archive:
        for file in sorted(runtime.rglob("*")):
            if file.is_file():
                archive.write(file,file.relative_to(runtime.parent).as_posix())
    with ZipFile(HERE/(NAME+"-sdk50.zip")) as archive:
        assert archive.testzip() is None
        expected=[NAME+".moc3",NAME+".cdi3.json",NAME+".model3.json",NAME+".vtube.json",
                  *textures,*("motions/"+f for f in names.values())]
        assert all(NAME+"/"+f in archive.namelist() for f in expected)
    print(f"{DURATION:.3f} seconds at {FPS} fps, {len(textures)} textures, {len(names)} motions")

if __name__=="__main__":
    main()
