"""Render v109 at 30 fps in one fixed Cubism Core camera."""
import json
import sys
from pathlib import Path

runtime, work, classes, cubism = map(Path,sys.argv[1:])
dev=runtime.parents[1]
sys.path.insert(0,str(dev/"nagi-fullbody-new-art-v3-tracking-v86/source"))
from verify_v86 import previous, read, FPS, HOLD

work.mkdir(parents=True,exist_ok=True)
rows=[]
index={}
for key, file in (("wave","wave"),("explain","explain"),("bow","bow"),("shift","shift"),("turncheck","TurnCheck")):
    motion=read(runtime/"motions"/f"{file}.motion3.json")
    length=motion["Meta"]["Duration"]
    count=round(length*FPS)+1
    idle=previous.row(ParamNagiBowEyeClose=0)
    rows.extend([idle]*HOLD)
    index[key]={"start":len(rows),"count":count,"duration":length}
    for i in range(count):
        values={"ParamNagiBowEyeClose":0}
        values.update({c["Id"]:previous.preview_runtime.sample(c,min(i/FPS,length)) for c in motion["Curves"]})
        rows.append(previous.row(**values))
    rows.extend([idle]*HOLD)
index["angles"]={}
for angle in (-16,-8,0,8,16):
    index["angles"][str(angle)]=len(rows)
    rows.append(previous.row(ParamAngleX=angle,ParamNagiBowEyeClose=0))
output=previous.preview_runtime.render(runtime,rows,work,classes,cubism,"v109-art-audit")
assert len(output)==len(rows)
(work/"frame-index.json").write_text(json.dumps(index,indent=2)+"\n",encoding="utf-8")
print(len(output),index,flush=True)
