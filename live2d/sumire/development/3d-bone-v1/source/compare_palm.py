"""Produce same-camera palm-turn comparisons and summarize Cubism Core measurements."""
from pathlib import Path
import csv
import json
import sys

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"verification"
FPS=24

def frame(folder,n):
    return Image.open(folder/f"frame-{n:04}.png")

def build(scratch):
    before=scratch/"before"
    after=scratch/"after"
    overview=scratch/"comparison"
    overview.mkdir(exist_ok=True)
    alpha0=scratch/"before-alpha"
    alpha1=scratch/"after-alpha"
    labels=("BEFORE","AFTER")
    for n in range(109):
        sheet=Image.new("RGB",(1024,1048),"#f8f6fa")
        title=ImageDraw.Draw(sheet)
        for x,folder,label in [(0,before,labels[0]),(512,after,labels[1])]:
            sheet.paste(frame(folder,n),(x,24))
            title.text((x+17,7),f"{label}  {n/FPS:0.3f}s   F{n:03d}",fill="#2e3857")
        sheet.save(overview/f"frame-{n:04}.png")

    keyframes=(0,32,40,48,56,78,80,108)
    sheet=Image.new("RGB",(4*236,4*494),"#f8f6fa")
    for i,n in enumerate(keyframes):
        pair=frame(overview,n).resize((472,483),Image.Resampling.LANCZOS)
        sheet.paste(pair,((i%2)*472,(i//2)*494))
    sheet.save(OUT/"palm-before-after-full-frames.jpg",quality=93,subsampling=0)

    # Each row uses an identical crop box from the two full frames. Panels are
    # consecutive 24 fps frames around the outbound and return trouble spots.
    def detail(rows,file):
        sheet=Image.new("RGB",(4*145,2+len(rows)*103),"#f8f6fa")
        title=ImageDraw.Draw(sheet)
        for i,n in enumerate(rows):
            b=frame(alpha0,n)
            a=frame(alpha1,n)
            union=Image.fromarray(np.maximum(np.asarray(a),np.asarray(b)))
            bounds=union.point(lambda x:255 if x>=8 else 0).getbbox()
            x,y,r,t=bounds
            cy=(y+t)//2
            cx=min(460,max(52,(x+r)//2))
            box=(cx-52,cy-29,cx+52,cy+29)
            for j,im in enumerate((frame(before,n),frame(after,n),b.convert("RGB"),a.convert("RGB"))):
                crop=im.crop(box).resize((145,81),Image.Resampling.LANCZOS)
                sheet.paste(crop,(j*145,i*103+20))
            for j,label in enumerate(("BEFORE","AFTER","BEFORE alpha","AFTER alpha")):
                title.text((j*145+5,i*103+4),f"{label} {n/FPS:0.3f}s",fill="#2e3857")
        sheet.save(OUT/file)
    detail(range(30,36),"palm-before-after-outbound.png")
    detail(range(76,82),"palm-before-after-return.png")

    with (OUT/"palm-alpha-comparison.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    altered=[r for r in rows if .27<float(r["input"])<.989]
    drift=0
    values=[]
    for n in range(109):
        b=np.asarray(frame(before,n))
        a=np.asarray(frame(after,n))
        d=np.any(b!=a,axis=-1)
        hands=np.maximum(np.asarray(frame(alpha0,n)),np.asarray(frame(alpha1,n)))>0
        drift=max(drift,int(np.count_nonzero(d&~hands)))
        values.append(int(np.count_nonzero(d)))
    first=np.asarray(frame(after,0))
    last=np.asarray(frame(after,108))
    shoe=max(int(np.count_nonzero(np.any(first[900:]!=np.asarray(frame(after,n))[900:],axis=-1))) for n in range(109))
    with (OUT/"palm-input-comparison.csv").open() as stream:
        inputs=next(csv.DictReader(stream))
    summary={
        "fps":FPS,
        "frames":109,
        "frames_changed":sum(n>0 for n in values),
        "max_changed_pixels_outside_hand_masks":drift,
        "change_on_neutral_pixels":values[0],
        "change_on_peak_pixels":values[56],
        "change_on_final_pixels":values[108],
        "after_start_end_pixel_difference":int(np.count_nonzero(np.any(first!=last,axis=-1))),
        "after_shoe_pixel_difference_max":shoe,
        "minimum_cuff_overlap_before":min(int(r["old_cuff_overlap"]) for r in rows),
        "minimum_cuff_overlap_after":min(int(r["new_cuff_overlap"]) for r in rows),
        "transition_frames_with_no_opaque_hand_pixels_before":sum(int(r["old_opaque"])==0 for r in altered),
        "transition_frames_with_no_opaque_hand_pixels_after":sum(int(r["new_opaque"])==0 for r in altered),
        "tested_parameter_inputs":int(inputs["samples"]),
        "maximum_fixed_drawable_vertex_delta":float(inputs["max_fixed_drawable_vertex_delta"]),
        "lowest_max_hand_layer_opacity_before":float(inputs["min_before_max_hand_opacity"]),
        "lowest_max_hand_layer_opacity_after":float(inputs["min_after_max_hand_opacity"]),
    }
    if any(summary[key] for key in ("max_changed_pixels_outside_hand_masks","change_on_neutral_pixels",
           "change_on_peak_pixels","change_on_final_pixels","after_start_end_pixel_difference",
           "after_shoe_pixel_difference_max","transition_frames_with_no_opaque_hand_pixels_after")):
        raise ValueError(summary)
    (OUT/"palm-revision-results.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8",newline="\n")
    print(json.dumps(summary,ensure_ascii=True))

if __name__=="__main__":
    build(Path(sys.argv[1]))
