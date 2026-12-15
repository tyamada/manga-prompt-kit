"""Redistribute point-cel timing in the introduction, keeping the face and audio curves."""
import argparse
import json
from pathlib import Path
import shutil
from uuid import NAMESPACE_URL,uuid5

from replay_audio_clock import Curve,configure

NAME="koyomi-point-intro-v23"
MOTION=Path("motions/introduction.motion3.json")
SELECTOR="ParamKoyomiPointRiseCel"
ORIGINAL_ATLASES=40
WINDOWS=((269,274,254),)


def read(path):
    return json.loads(path.read_text())


def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n")


def install(before,export,after):
    shutil.copytree(before,after)
    old_model,=after.glob("*.model3.json")
    config_path,=after.glob("*.vtube.json")
    spec=read(old_model)
    refs=spec["FileReferences"]
    for key,extension in (("Moc","moc3"),("DisplayInfo","cdi3.json")):
        (after/refs[key]).unlink()
        refs[key]=f"{NAME}.{extension}"
        shutil.copy2(export/refs[key],after/refs[key])
    refs["Textures"]=refs["Textures"][:ORIGINAL_ATLASES]
    count=len(list(export.glob("texture_*.png")))
    assert count>ORIGINAL_ATLASES
    for index in range(ORIGINAL_ATLASES,count):
        filename=f"texture_{index}.png"
        shutil.copy2(export/filename,after/"textures"/filename)
        refs["Textures"].append(f"textures/{filename}")
    old_model.unlink()
    write(after/(NAME+".model3.json"),spec)
    config=read(config_path)
    config_path.unlink()
    config["FileReferences"]["Model"]=NAME+".model3.json"
    config.update(Name="小坂こよみ 自己紹介の指立て v23",ModelFolder=after.name,ModelID=uuid5(NAMESPACE_URL,NAME).hex)
    write(after/(NAME+".vtube.json"),config)

    path=after/MOTION
    doc=read(path)
    target=next(c for c in doc["Curves"] if c["Id"]==SELECTOR)
    curve=Curve(target)
    def boundary(n):
        return round((n-.5)/60,8)
    pairs=list(zip(curve.times[1:],curve.values[1:],strict=True))
    assert set(curve.modes)=={2}
    values=pairs[:]
    for first,last,first_cel in WINDOWS:
        start,end=boundary(first),boundary(last)
        values=[(t,v) for t,v in values if t<start or t>end]
        values.extend((boundary(n),first_cel+n-first) for n in range(first,last))
        values.append((end,curve.value(end)))
    values.sort()
    assert all(a[0]<b[0] for a,b in zip(values,values[1:]))
    target["Segments"]=[0,0]
    for t,v in values:
        target["Segments"].extend((2,t,v))
    diff=len(values)-len(pairs)
    doc["Meta"]["TotalSegmentCount"]+=diff
    doc["Meta"]["TotalPointCount"]+=diff
    write(path,doc)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("install","preview"))
    p.add_argument("paths",type=Path,nargs="+")
    args=p.parse_args()
    if args.mode=="install":
        install(*args.paths)
    else:
        configure(*args.paths)
