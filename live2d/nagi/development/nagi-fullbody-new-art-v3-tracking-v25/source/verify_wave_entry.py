"""Compare the completed wave entry and hold the accepted raised/return poses fixed."""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
V24=ROOT.with_name(ROOT.name.removesuffix("25")+"24")
sys.path.insert(0,str(ROOT.with_name(ROOT.name.removesuffix("25")+"21")/"source"))
from verify_sleeve_hair import (FPS,MOTIONS,body_image,encode,exterior,model_mask,
                                package,pair_measures,previous,read,sheet)

AREA=(93,156,278,544)
KEYS=(8,29,46,49)
BOX=(88,220,334,574)


def hand(frame):
    pixels=frame[340:580,80:229].astype("int16")
    r,g,b=pixels.transpose(2,0,1)
    y,x=np.where((r>126)&(r-g>13)&(r-b>22))
    if not len(x):
        return None
    return [float(np.median(x)+80),float(np.median(y)+340)]


def main(args):
    old,new=package(args.work,V24,ROOT)
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    rows,spans=[],{}
    for motion in MOTIONS:
        start=len(rows)
        animation=read(old/"motions"/f"{motion}.motion3.json")
        duration=animation["Meta"]["Duration"]
        for i in range(math.ceil(duration*FPS)+2):
            t=min(i/FPS,duration)
            rows.append(previous.row(**{
                c["Id"]:previous.preview_runtime.sample(c,t) for c in animation["Curves"]}))
        spans[motion]=slice(start,len(rows))
    render=lambda runtime,name: previous.preview_runtime.render(
        runtime,rows,args.work,args.work,args.cubism,"wave-entry-"+name)
    before,after=render(old,"v24"),render(new,"v25")
    a,b=before[spans["wave"]],after[spans["wave"]]
    originals=[body_image(f"wave-{i:02}")[0] for i in range(1,5)]
    art_masks=[exterior(model_mask(np.asarray(frame))) for frame in originals]
    measurements={}
    for i,key in enumerate(KEYS):
        art_mask=art_masks[i]
        measurements[f"wave-{i+1:02}"]={"frame":key,"seconds":key/FPS,
           "v24":pair_measures(art_mask,exterior(model_mask(a[key])),AREA),
           "v25":pair_measures(art_mask,exterior(model_mask(b[key])),AREA)}
    peak=measurements["wave-01"]
    assert peak["v25"]["edge_mean_px"]<peak["v24"]["edge_mean_px"]
    start_and_return = {i:int(abs(a[i].astype("int16")-b[i]).max()) for i in (0,29,46,49,60,82)}
    assert max(start_and_return.values())<=1
    assert np.array_equal(b[0],b[-1])
    motion_deltas={}
    for k,span in spans.items():
        if k=="wave":
            continue
        motion_deltas[k]={"frames":len(before[span]),
                    "max_channel_delta":max(int(abs(x.astype("int16")-y).max())
                                             for x,y in zip(before[span],after[span],strict=True))}
    assert max(item["max_channel_delta"] for item in motion_deltas.values())<=1
    median={"reference":hand(np.asarray(originals[0])),"v24":hand(a[8]),"v25":hand(b[8])}
    assert abs(median["v25"][1]-median["reference"][1])<abs(median["v24"][1]-median["reference"][1])
    entry_path=[[hand(frame) for frame in clip[:22]] for clip in (a,b)]
    max_step={}
    for version,path in zip(("v24","v25"),entry_path,strict=True):
        steps=[float(np.linalg.norm(np.subtract(q,p))) for p,q in zip(path,path[1:]) if p and q]
        max_step[version]=round(max(steps),2)
    changed=[]
    for i,(x,y) in enumerate(zip(a,b,strict=True)):
        if abs(x.astype("int16")-y).max()>1:
            changed.append(i)
    tiles=[(f"原画01 と {i/FPS:.2f} 秒", (originals[0],Image.fromarray(a[i]),Image.fromarray(b[i])))
           for i in (5,7,8,10,13,17)]
    sheet(tiles,BOX,258,2,"あいさつ01　上げ始めの腕",out/"wave-01-entry.jpg",labels="原画 / v24 / v25")
    encode(a,b,out/"wave-v24-v25.mp4",("v24","v25"),detail_box=BOX)
    previous.write(out/"wave-entry-verification.json",{"comparison_rgb_threshold_both_images":19,
        "arms_at_keys":measurements,"wave_01_hand_center_px":median,
        "entry_hand_centers_through_frame_21_px":dict(zip(("v24","v25"),entry_path,strict=True)),
        "entry_max_hand_step_px":max_step,"changed_frames_over_one_level":changed,
        "max_rgb_delta_at_controls":start_and_return,"other_motion_controls":motion_deltas,
        "checked_wave_frames":len(b),"return_equals_idle":True})
    previous.make_zip(new,args.work/f"{ROOT.name}-VTS.zip")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    main(parser.parse_args())
