"""Audit the full-body take and assemble the fixed-camera comparison."""
from pathlib import Path
from collections import defaultdict
import csv
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"verification"
FPS=24
COLOR=(248,246,250)
FLOOR=990

def frame(folder,n):
    return Image.open(folder/f"frame-{n:04d}.png").convert("RGB")

def tables():
    with (OUT/"bone-projection-frames.csv").open() as f:
        rows=list(csv.DictReader(f))
    by_frame=defaultdict(dict)
    stats={}
    for r in rows:
        n=int(r["frame"])
        by_frame[n][r["joint"]]=(float(r["screen_x"]),float(r["screen_y"]),float(r["z"]))
        stats[n]=(float(r["weight"]),float(r["bow"]))
    skeleton=json.loads((OUT/"recalibrated-skeleton.json").read_text(encoding="utf8"))
    edges=[(j["parent"],j["id"]) for j in skeleton["joints"] if j["parent"] and j["parent"]!="world"]
    return rows, by_frame,stats,edges

def measures(frames,rows,points,stats):
    neutral=np.asarray(frame(frames,0))
    floor_diff=0
    for n in range(205):
        img=np.asarray(frame(frames,n))
        floor_diff=max(floor_diff,int(np.any(neutral[949:]!=img[949:],axis=2).sum()))
    frames_back=[0,111,115,200,204]
    rgb_return={str(n):int(np.any(neutral!=np.asarray(frame(frames,n)),axis=2).sum()) for n in frames_back}
    joint_bound=max(math.dist(points[0][name],d[name]) for d in points.values()
                    for name in ("ankleR","ankleL","footBallR","footBallL","toeR","toeL"))
    differential=max(abs(float(r["parent_distance_error_px"])) for r in rows if r["joint"]!="pelvis")
    contacts={}
    for k in ("front","oblique","side"):
        contacts[k]={s:xy for s,xy in json.loads((OUT/"measured-anchors.json").read_text(encoding="utf8"))[k].items()
                     if s.startswith("floorContact")}
    with (OUT/"contacts-core.csv").open() as f:
        core=next(csv.DictReader(f))
    first=points[0]["pelvis"]
    result={
        "fps":FPS,"frames_including_end":205,"floor_raster_max_difference_px":floor_diff,
        "rgb_difference_at_neutral_checkframes":rgb_return,
        "max_ankle_toe_movement_projected_px":joint_bound,
        "max_parent_length_error_excluding_root_translation_px":differential,
        "left_pelvis_shift_px":round(min(p["pelvis"][0] for p in points.values())-first[0],3),
        "right_pelvis_shift_px":round(max(p["pelvis"][0] for p in points.values())-first[0],3),
        "peak_bow_head_depth_change_px":round(points[148]["head"][2]-points[0]["head"][2],3),
        "min_projected_knee_spacing_px":round(min(q["kneeL"][0]-q["kneeR"][0] for q in points.values()),3),
        "measured_sole_contacts_px":contacts,
        "core_audit":{k:float(v) for k,v in core.items()},
    }
    if floor_diff or rgb_return["204"] or joint_bound or differential>1e-4 or result["min_projected_knee_spacing_px"]<30:
        raise ValueError(result)
    (OUT/"contact-results.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    print(json.dumps(result,ensure_ascii=True))

def montage(frames,points,stats,edges):
    root=frames.parent
    clips=root/"comparison"
    clips.mkdir(exist_ok=True)
    for f in range(205):
        im=frame(frames,f)
        pose=Image.blend(im,Image.new("RGB",im.size,COLOR),.67)
        overlay=ImageDraw.Draw(pose)
        joints=points[f]
        for a,b in edges:
            color="#b35c63" if a.endswith("R") else "#238b8b" if a.endswith("L") else "#39557a"
            px,py=joints[a][:2];x,y=joints[b][:2]
            overlay.line((px,py,x,y),fill=color,width=3)
            overlay.ellipse((x-2,y-2,x+2,y+2),fill=color)
        overlay.line((108,FLOOR,408,FLOOR),fill="#255d93",width=2)
        for x in (217,293):
            overlay.rectangle((x-3,FLOOR-2,x+3,FLOOR+2),fill="#315eab")
        sheet=Image.new("RGB",(1024,1054),COLOR)
        sheet.paste(im,(0,24));sheet.paste(pose,(512,24))
        pen=ImageDraw.Draw(sheet)
        w,b=stats[f]
        pen.text((12,6),f"CUBISM CORE   {f/24:0.3f}s   F{f:03}",fill="#283652")
        pen.text((524,6),f"3D BONE PROJECTION  /  Weight {w:+.2f}  Bow {b:.2f}",fill="#283652")
        sheet.save(clips/f"frame-{f:04d}.png")
    samples=(0,30,60,81,111,135,148,158,178,204)
    panel=Image.new("RGB",(5*195,2*409),COLOR)
    pen=ImageDraw.Draw(panel)
    for i,f in enumerate(samples):
        x=i%5*195;y=i//5*409
        panel.paste(frame(frames,f).resize((195,390),Image.Resampling.LANCZOS),(x,y+18))
        pen.text((x+6,y+3),f"{f/24:.3f} s  /  F{f}",fill="#283652")
    panel.save(OUT/"fullbody-keyframes.jpg",quality=92,subsampling=0)
    smalls=(0,30,81,148,204)
    detail=Image.new("RGB",(5*226,442),COLOR)
    pen=ImageDraw.Draw(detail)
    for i,f in enumerate(smalls):
        pair=frame(clips,f)
        thumb=pair.crop((512,24,1024,1048)).resize((218,436),Image.Resampling.LANCZOS)
        detail.paste(thumb,(i*226,5))
        pen.text((i*226+7,7),f"{f/24:.3f}s F{f}",fill="#283652")
    detail.save(OUT/"bone-contact-comparison.jpg",quality=92,subsampling=0)

if __name__=="__main__":
    frames=Path(sys.argv[1])
    rows,points,stats,edges=tables()
    measures(frames,rows,points,stats)
    montage(frames,points,stats,edges)
