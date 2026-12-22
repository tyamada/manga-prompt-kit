"""Compare the original art and both palm-turn renders at the original camera."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"verification"
FPS=24
COLOR=(248,246,250)
ELBOW=(138,322,186,384)

def rendered(folder,frame):
    return Image.open(folder/f"frame-{frame:04d}.png").convert("RGB")

def flatten(image):
    rgba=image.convert("RGBA")
    background=Image.new("RGBA",rgba.size,(*COLOR,255))
    background.alpha_composite(rgba)
    return background.convert("RGB")

def make_comparisons(scratch,art,before,after):
    frames=scratch/"comparison"
    frames.mkdir(exist_ok=True)
    for frame in range(109):
        sheet=Image.new("RGB",(512*3,1048),COLOR)
        draw=ImageDraw.Draw(sheet)
        draw.text((12,6),"ORIGINAL ART  /  NEUTRAL",fill="#29344a")
        for col,(im,label) in enumerate([(art,""),(rendered(before,frame),"BEFORE"),(rendered(after,frame),"AFTER")]):
            sheet.paste(im,(col*512,24))
            if label:
                draw.text((col*512+12,6),f"{label}  {frame/FPS:.3f}s  F{frame:03}",fill="#29344a")
        sheet.save(frames/f"frame-{frame:04d}.png")

    samples=(0,31,54,80,86,108)
    board=Image.new("RGB",(3*205*2,3*425),COLOR)
    for i,frame in enumerate(samples):
        tile=rendered(frames,frame).resize((615,419),Image.Resampling.LANCZOS)
        board.paste(tile,((i%2)*615,(i//2)*425))
    board.save(OUT/"elbow-before-after-full-frames.jpg",quality=93,subsampling=0)

    def closeup(samples,name):
        box=(128,277,224,395)
        size=(146,180)
        panel=Image.new("RGB",(len(samples)*size[0],3*(size[1]+23)),COLOR)
        draw=ImageDraw.Draw(panel)
        for i,frame in enumerate(samples):
            images=(art,rendered(before,frame),rendered(after,frame))
            for j,(im,label) in enumerate(zip(images,("ORIGINAL","BEFORE","AFTER"))):
                x,y=i*size[0],j*(size[1]+23)
                panel.paste(im.crop(box).resize(size,Image.Resampling.LANCZOS),(x,y+21))
                text=label if j==0 else f"{label} {frame/FPS:.3f}s"
                draw.text((x+8,y+5),text,fill="#29344a")
        panel.save(OUT/name)
    closeup(range(30,36),"elbow-palm-outbound-frames.png")
    closeup(range(78,84),"elbow-palm-return-frames.png")

    parts_old=Image.open(scratch/"parts-neutral-before.png")
    parts_new=Image.open(OUT/"parts-neutral.png")
    box=(138,322,186,384)
    panel=Image.new("RGB",(5*168,246),COLOR)
    draw=ImageDraw.Draw(panel)
    for i,(im,label) in enumerate(((art,"ORIGINAL ART"),(flatten(parts_old),"BEFORE PARTS"),
        (rendered(before,0),"BEFORE CORE"),(flatten(parts_new),"AFTER PARTS"),(rendered(after,0),"AFTER CORE"))):
        tile=im.crop(box).resize((168,217),Image.Resampling.NEAREST)
        panel.paste(tile,(i*168,26))
        draw.text((i*168+7,6),label,fill="#29344a")
    panel.save(OUT/"elbow-original-edge-detail.png")

def checks(scratch,art,before,after):
    raw=np.asarray(art.convert("RGBA").crop(ELBOW))
    alpha=raw[:,:,3]>=224
    luma=raw[:,:,:3]@np.array([.2126,.7152,.0722])
    original_dark=alpha&(luma<145)
    missing=[]
    parts_missing=[]
    for i,folder in enumerate((before,after)):
        background=np.all(np.asarray(rendered(folder,0).crop(ELBOW))==COLOR,axis=2)
        true_drop=alpha&background
        missing.append((int(true_drop.sum()),int((true_drop&original_dark).sum())))
        path=scratch/"parts-neutral-before.png" if i==0 else OUT/"parts-neutral.png"
        mask=np.asarray(Image.open(path).convert("RGBA").crop(ELBOW))[:,:,3]
        parts_missing.append(int((alpha&(mask==0)).sum()))
    a=np.asarray(rendered(after,0))
    finish=np.asarray(rendered(after,108))
    shoe_max=0
    max_other=0
    for frame in range(109):
        b=np.asarray(rendered(before,frame))
        c=np.asarray(rendered(after,frame))
        changed=np.any(b!=c,axis=2)
        # All approved changed torso pixels are within the right-sleeve area.
        outside=changed.copy()
        outside[198:455,:217]=False
        max_other=max(max_other,int(outside.sum()))
        shoe_max=max(shoe_max,int(np.any(a[900:]!=c[900:],axis=2).sum()))
    with (OUT/"elbow-continuity-frames.csv").open() as file:
        rows=list(csv.DictReader(file))
    with (OUT/"elbow-retained-geometry.csv").open() as file:
        geo=next(csv.DictReader(file))
    summary={
        "frames":len(rows),"fps":FPS,
        "missing_original_opaque_pixels_parts_before_after":parts_missing,
        "missing_original_opaque_pixels_core_before_after":[x[0] for x in missing],
        "missing_original_dark_pixels_core_before_after":[x[1] for x in missing],
        "after_start_end_rgb_difference":int(np.any(a!=finish,axis=2).sum()),
        "shoe_max_rgb_difference":shoe_max,
        "max_changed_pixels_outside_right_sleeve_area":max_other,
        "max_hand_alpha_difference":max(int(r["hand_alpha_diff"]) for r in rows),
        "min_sleeve_cuff_overlap_before_after":[min(int(r[key]) for r in rows)
            for key in ("old_sleeve_cuff_overlap","new_sleeve_cuff_overlap")],
        "min_hand_cuff_overlap_before_after":[min(int(r[key]) for r in rows)
            for key in ("old_hand_cuff_overlap","new_hand_cuff_overlap")],
        "largest_disconnected_after_sleeve_island":max(int(r["new_disconnected_sleeve_island"]) for r in rows),
        "fixed_geometry_samples":int(geo["samples"]),
        "max_fixed_geometry_vertex_delta":float(geo["max_fixed_drawable_vertex_delta"]),
    }
    print(json.dumps(summary,ensure_ascii=True))
    if parts_missing[1]>0 or missing[1][1]>0 or max_other or shoe_max or summary["after_start_end_rgb_difference"]:
        raise ValueError("The seam, contact or retained-region check failed")
    if min(summary["min_sleeve_cuff_overlap_before_after"])<=0 or summary["max_hand_alpha_difference"]:
        raise ValueError("The cuff overlap or the hand mask changed")
    (OUT/"elbow-revision-results.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8",newline="\n")

if __name__=="__main__":
    scratch=Path(sys.argv[1])
    art=Image.open(ROOT/"art/front.png")
    before,after=scratch/"before",scratch/"after"
    checks(scratch,art,before,after)
    make_comparisons(scratch,flatten(art),before,after)
