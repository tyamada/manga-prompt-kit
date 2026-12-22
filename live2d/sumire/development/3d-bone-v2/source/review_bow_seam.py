"""Inspect the bow against its new illustration and audit the hem revision."""
from pathlib import Path
import csv
import io
import json
import subprocess
import sys

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"verification"
BASE="c3d851d6"
REL="live2d/sumire/development/3d-bone-v2"
RAW_CENTER=511.25
SCALE=70/104.5
FLOOR=990
BASE_BG="#f8f6fa"

# Visually marked extrema and join points, not anatomical or perspective ground truth.
MARKS={
 "crown":((514,69),(257,162)),
 "hair_outer_R":((327,272),(156,249)),
 "hair_outer_L":((697,268),(354,252)),
 "lid_R":((464,355),(232,273)),
 "lid_L":((555,355),(283,273)),
 "bridge":((511,370),(257,280)),
 "chin":((512,407),(257,294)),
 "hair_tip_R":((427,403),(207,293)),
 "hair_tip_L":((592,405),(309,291)),
 "shoulder_R":((330,342),(175,287)),
 "shoulder_L":((697,342),(341,287)),
}

def rgb(p):
    return Image.open(p).convert("RGB")

def frame(p,n):
    return rgb(p/f"frame-{n:04}.png")

def registered(x,y):
    return 256+(x-RAW_CENTER)*SCALE,FLOOR+(y-1489)*SCALE

def original():
    draw=rgb(ROOT/"art/bow-raw.png")
    return draw.transform((512,1024),Image.Transform.AFFINE,
        (1/SCALE,0,RAW_CENTER-256/SCALE,0,1/SCALE,1489-FLOOR/SCALE),Image.Resampling.BICUBIC)

def csv_rows(path,header,rows):
    with path.open("w",newline="",encoding="utf8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(header);w.writerows(rows)

def read_old(name):
    data=subprocess.check_output(["git","show",f"{BASE}:{REL}/source/parts/{name}.png"],cwd=ROOT)
    return Image.open(io.BytesIO(data))

def texture_check():
    result=[]
    for name in ("SkirtUnder","ThighR","ThighL"):
        samples=[]
        for im in (read_old(name),Image.open(ROOT/"source/parts"/(name+".png"))):
            data=np.asarray(im.convert("RGBA")).astype(np.int16)
            r,g,b,a=data.transpose(2,0,1)
            foreign=(r>=154)&(r>g+11)&(r>b+26) if name=="SkirtUnder" else (r<145)&(b>=r)
            samples.append(int(np.count_nonzero(foreign&(a>=224))))
        result.append((name,*samples))
    csv_rows(OUT/"bow-hem-layer-check.csv",("layer","foreign_material_pixels_before","foreign_material_pixels_after"),result)
    return result

def steps(im):
    rgb=np.asarray(im).astype(np.int16)
    r,g,b=rgb.transpose(2,0,1)
    skin=(r>=154)&(r>g+11)&(r>b+26)
    edges=[]
    for y in range(560,611):
        a=np.flatnonzero(skin[y,140:250])
        b=np.flatnonzero(skin[y,263:380])
        edges.append((y,int(a.min()+140) if len(a) else None,int(b.max()+263) if len(b) else None))
    return [max((abs(a[i]-b[i]) for a,b in zip(edges,edges[1:]) if a[i] is not None and b[i] is not None),default=0) for i in (1,2)]

def metrics(before,after):
    rows=[]
    max_top=0; max_shoes=0
    for n in range(205):
        a,b=(frame(r,n) for r in (before,after))
        ar,br=np.asarray(a),np.asarray(b)
        max_top=max(max_top,int(np.count_nonzero(np.any(ar[:400]!=br[:400],axis=-1))))
        max_shoes=max(max_shoes,int(np.count_nonzero(np.any(ar[949:]!=br[949:],axis=-1))))
        rows.append((n,round(n/24,6),*steps(a),*steps(b)))
    csv_rows(OUT/"bow-hem-outline-frames.csv",("frame","seconds","before_outer_right_step","before_outer_left_step",
        "after_outer_right_step","after_outer_left_step"),rows)
    comparison=[]
    for name,(raw,core) in MARKS.items():
        p,q=registered(*raw)
        comparison.append((name,*raw,round(p,2),round(q,2),*core,round(core[0]-p,2),round(core[1]-q,2)))
    csv_rows(OUT/"bow-upper-landmarks.csv",("landmark","raw_x","raw_y","reference_registered_x","reference_registered_y",
        "core_frame_148_x","core_frame_148_y","core_minus_reference_x","core_minus_reference_y"),comparison)
    rest=np.asarray(frame(after,0));final=np.asarray(frame(after,204))
    result={
        "baseline":BASE,"comparison_fps":24,"frame_count":len(rows),"peak_frame":148,
        "raw_reference_floor_registration_scale":round(SCALE,6),
        "peak_outline_step_px_before":list(rows[148][2:4]),"peak_outline_step_px_after":list(rows[148][4:6]),
        "bow_frames_max_outline_step_before":[max(r[i] for r in rows[125:196]) for i in (2,3)],
        "bow_frames_max_outline_step_after":[max(r[i] for r in rows[125:196]) for i in (4,5)],
        "max_upper_raster_difference_above_y400":max_top,
        "max_shoe_raster_difference_from_baseline":max_shoes,
        "after_start_end_raster_difference_px":int(np.count_nonzero(np.any(rest!=final,axis=-1))),
        "layer_color_check":texture_check(),
    }
    if max_top or max_shoes or result["after_start_end_raster_difference_px"]:raise ValueError(result)
    (OUT/"bow-seam-review-results.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")
    print(json.dumps(result))

def sheet(before,after):
    ref=original()
    peak=frame(before,148)
    sample=[("ORIGINAL - SHOE-ALIGNED",ref),("CORE 6.167s - DEEPEST",peak),
            ("CORE 5.667s - ENTRY",frame(before,136)),("CORE 7.125s - RETURN",frame(before,171))]
    # Use a shared floor registration and window for all upper-body panels.
    box=(112,23,399,359)
    uv=Image.new("RGB",(4*287,360),BASE_BG)
    draw=ImageDraw.Draw(uv)
    for i,(label,img) in enumerate(sample):
        x=i*287
        uv.paste(img.crop(box),(x,23))
        draw.text((x+9,6),label,fill="#26334a")
        if i in (0,1):
            for name,(old,new) in MARKS.items():
                a,b=registered(*old) if i==0 else new
                a,b=a+x-box[0],b+23-box[1]
                color="#62d5ca" if name.startswith(("lid","bridge","chin")) else "#f1a95d"
                draw.ellipse((a-3,b-3,a+3,b+3),outline=color,width=2)
    uv.save(OUT/"bow-upper-art-comparison.png")
    full=Image.new("RGB",(768,539),BASE_BG)
    pen=ImageDraw.Draw(full)
    for i,(label,img) in enumerate((("BOW ART",ref),("CORE BEFORE 6.167s",peak),
        ("CORE AFTER 6.167s",frame(after,148)))):
        full.paste(img.resize((256,512),Image.Resampling.LANCZOS),(i*256,22))
        pen.text((i*256+10,5),label,fill="#26334a")
    full.save(OUT/"bow-fullbody-art-comparison.jpg",quality=94,subsampling=0)
    frames=(0,136,142,148,158,171,204)
    box=(137,485,382,632)
    bw,bh=200,120
    result=Image.new("RGB",(len(frames)*bw,2*(bh+23)),BASE_BG)
    pen=ImageDraw.Draw(result)
    for j,(label,path) in enumerate((("BEFORE",before),("AFTER",after))):
        for i,n in enumerate(frames):
            x=i*bw;y=j*(bh+23)
            result.paste(frame(path,n).crop(box).resize((bw,bh),Image.Resampling.LANCZOS),(x,y+20))
            pen.text((x+6,y+4),f"{label}  {n/24:.3f}s",fill="#26334a")
    result.save(OUT/"bow-hem-before-after-frames.png")

if __name__=="__main__":
    before,after=map(Path,sys.argv[1:])
    metrics(before,after)
    sheet(before,after)
