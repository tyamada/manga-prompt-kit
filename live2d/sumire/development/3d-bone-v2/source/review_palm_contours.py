"""Inspect the visible right-hand silhouette in aligned before/after Core frames."""
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from palm_gesture import PalmPose, angle, bind_arm, smooth
from project_bones import PRESENT
from review_bow_seam import frame
from review_bow_upper import OUT, ROOT, count_difference, panel

FRAMES = 109


def value(time):
    for (t,a),(u,b) in zip(PRESENT,PRESENT[1:]):
        if time<=u:
            return a+(b-a)*smooth((time-t)/(u-t))
    return 0


def aligned_shape(im,pose):
    data=np.asarray(im,dtype=np.int16)
    r,g,b=data.transpose(2,0,1)
    skin=(r>135)&(r>g+12)&(r>b+18)
    pose_axis=pose.hand@(pose.bind[3]-pose.bind[2])
    rotation=np.degrees(angle(pose_axis))
    matrix=cv2.getRotationMatrix2D(tuple(pose.wrist),rotation,1)
    matrix[:,2]+=np.array([18,41])-pose.wrist
    shape=cv2.warpAffine(skin.astype(np.uint8),matrix,(122,85),flags=cv2.INTER_NEAREST)
    shape[:,:19]=0
    solid=shape.astype(bool)
    luminance=cv2.warpAffine(data.mean(axis=2).astype(np.uint8),matrix,(122,85))
    border=cv2.dilate(shape,np.ones((3,3),np.uint8)).astype(bool)
    border[:,:20]=False
    return solid,int((border&(luminance>=58)&(luminance<146)).sum())


def review(before,after,video_dir):
    neutral=frame(after,0)
    bottom=max(count_difference(frame(before,n),frame(after,n),560) for n in range(FRAMES))
    idle=count_difference(neutral,frame(after,FRAMES-1))
    if bottom or idle:
        raise ValueError(f"Lower body {bottom}, idle {idle}")
    bind=bind_arm()
    area_changes=[[],[]]
    active_edges=[[],[]]
    narrow_phase=[[],[]]
    previous=[None,None]
    video_dir.mkdir(parents=True,exist_ok=True)
    with (OUT/"palm-contour-frames.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("frame","seconds","present","before_skin_px","after_skin_px",
                    "before_dark_edge_px","after_dark_edge_px","before_shape_delta_px","after_shape_delta_px"))
        for n in range(FRAMES):
            p=value(n/24)
            pose=PalmPose(bind,p)
            images=[frame(path,n) for path in (before,after)]
            rows=[aligned_shape(im,pose) for im in images]
            changes=[int(np.count_nonzero(old!=new)) if old is not None else 0
                     for old,(new,_) in zip(previous,rows)]
            change_window=.46<=p<=.78 and .46<=value((n-1)/24)<=.78
            if change_window:
                for sample,delta in zip(area_changes,changes):
                    sample.append(delta)
                for sample,(_,dark) in zip(active_edges,rows):
                    sample.append(dark)
            if .58<=p<=.74:
                for sample,(shape,dark) in zip(narrow_phase,rows):
                    sample.append((int(shape.sum()),dark))
            w.writerow((n,round(n/24,6),round(p,6),*(int(shape.sum()) for shape,_ in rows),
                        *(dark for _,dark in rows),*changes))
            previous=[shape for shape,_ in rows]
            pair=Image.new("RGB",(1024,1048),"#f6f4f8")
            draw=ImageDraw.Draw(pair)
            for i,(title,im) in enumerate(zip(("BEFORE","AFTER"),images)):
                pair.paste(im,(512*i,24))
                draw.text((512*i+9,6),f"{title} {n/24:.3f} s / {n:03d}",fill="#302639")
            pair.save(video_dir/f"frame-{n:04}.png")
    summary=dict(baseline="de0accab",fps=24,frames=FRAMES,changed_pixels_y560_to_floor=bottom,
                 final_idle_pixel_difference=idle,compared_transitions=len(area_changes[0]),
                 max_wrist_aligned_silhouette_step=[max(s) for s in area_changes],
                 median_dark_border_pixels=[float(np.median(s)) for s in active_edges],
                 min_turn_skin_pixels=[min(a for a,_ in s) for s in narrow_phase],
                 min_turn_dark_border_pixels=[min(b for _,b in s) for s in narrow_phase])
    if max(area_changes[1])>=max(area_changes[0]):
        raise ValueError("The largest wrist-aligned contour step did not improve")
    (OUT/"palm-contour-results.json").write_text(
        json.dumps(summary,indent=2)+"\n",encoding="utf-8",newline="\n")
    samples=(24,29,33,36,48,65,68,72,108)
    panel([[(f"{title} {n/24:.3f} s",frame(path,n)) for n in samples]
           for title,path in (("BEFORE",before),("AFTER",after))],
          "palm-contour-full.jpg",scale=.28)
    for name,nums in (("entry",range(28,37)),("return",range(64,73))):
        panel([[(f"{title} {n/24:.3f} s",frame(path,n)) for n in nums]
               for title,path in (("BEFORE",before),("AFTER",after))],
              f"palm-contour-{name}.png",box=(0,265,206,490),scale=.83)
    art=Image.open(ROOT/"art/palm-present-raw.png").convert("RGB")
    illustration=art.crop((14,345,342,652)).resize((205,192),Image.Resampling.LANCZOS)
    panel([[("PALM ART",illustration),("BEFORE 2.000 s",frame(before,48).crop((0,197,205,389))),
            ("AFTER 2.000 s",frame(after,48).crop((0,197,205,389)))]],
          "palm-contour-sleeve.png",box=(0,0,205,192),scale=1.55)


if __name__=="__main__":
    review(*map(Path,sys.argv[1:]))
