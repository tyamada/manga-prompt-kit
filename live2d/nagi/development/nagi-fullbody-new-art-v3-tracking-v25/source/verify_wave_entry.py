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
    old,new=package(args.work,args.base,args.target)
    versions=tuple(p.name.rsplit("-",1)[-1] for p in (args.base,args.target))
    out=args.target/"preview"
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
    before,after=render(old,versions[0]),render(new,versions[1])
    a,b=before[spans["wave"]],after[spans["wave"]]
    originals=[body_image(f"wave-{i:02}")[0] for i in range(1,5)]
    art_masks=[exterior(model_mask(np.asarray(frame))) for frame in originals]
    measurements={}
    keys=(8,29,46,51) if args.return_phase else KEYS
    for i,key in enumerate(keys):
        art_mask=art_masks[i]
        measurements[f"wave-{i+1:02}"]={"frame":key,"seconds":key/FPS,
           versions[0]:pair_measures(art_mask,exterior(model_mask(a[key])),AREA),
           versions[1]:pair_measures(art_mask,exterior(model_mask(b[key])),AREA)}
    peak=measurements["wave-04" if args.return_phase else "wave-01"]
    peak_change = peak[versions[1]]["edge_mean_px"] - peak[versions[0]]["edge_mean_px"]
    if args.allow_peak_delta_px is None:
        assert peak_change < 0
    else:
        assert peak_change <= args.allow_peak_delta_px
    control_frames=(0,8,29,46,60,82) if args.return_phase else (0,29,46,49,60,82)
    start_and_return={i:int(abs(a[i].astype("int16")-b[i]).max()) for i in control_frames}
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
    if args.return_phase:
        def locate_hand(frame):
            r,g,b=frame[157:443,50:251].astype("int16").transpose(2,0,1)
            yy,xx=np.where((r>143)&(r-g>14)&(r-b>20))
            if not len(xx):
                return None
            near_wrist=yy>=yy.max()-5
            return {"center":[float(np.median(xx)+50),float(np.median(yy)+157)],
                    "wrist":[float(np.median(xx[near_wrist])+50),int(yy.max()+157)]}
        median={"reference":locate_hand(np.asarray(originals[3])),
                versions[0]:locate_hand(a[51]),versions[1]:locate_hand(b[51])}
        assert np.linalg.norm(np.subtract(median[versions[1]]["center"],median["reference"]["center"])) < 6
        start=46
        path=[[locate_hand(frame)["center"] for frame in clip[46:61]] for clip in (a,b)]
    else:
        median={"reference":hand(np.asarray(originals[0])),versions[0]:hand(a[8]),versions[1]:hand(b[8])}
        assert abs(median[versions[1]][1]-median["reference"][1])<abs(median[versions[0]][1]-median["reference"][1])
        start=0
        path=[[hand(frame) for frame in clip[:22]] for clip in (a,b)]
    max_step={}
    for version,centers in zip(versions,path,strict=True):
        steps=[float(np.linalg.norm(np.subtract(q,p))) for p,q in zip(centers,centers[1:]) if p and q]
        max_step[version]=round(max(steps),2)
    changed=[]
    for i,(x,y) in enumerate(zip(a,b,strict=True)):
        if abs(x.astype("int16")-y).max()>1:
            changed.append(i)
    if args.return_phase:
        box=(53,154,320,433)
        tiles=[(f"原画04 と {i/FPS:.2f} 秒", (originals[3],Image.fromarray(a[i]),Image.fromarray(b[i])))
               for i in (47,49,51,53,56,59)]
        title,basename="あいさつ04　腕を戻し始める姿勢","wave-04-return"
    else:
        box=BOX
        tiles=[(f"原画01 と {i/FPS:.2f} 秒", (originals[0],Image.fromarray(a[i]),Image.fromarray(b[i])))
               for i in (5,7,8,10,13,17)]
        title,basename="あいさつ01　上げ始めの腕","wave-01-entry"
    sheet(tiles,box,258,2,title,out/f"{basename}.jpg",labels=f"原画 / {versions[0]} / {versions[1]}")
    encode(a,b,out/f"wave-{versions[0]}-{versions[1]}.mp4",versions,detail_box=box)
    record={"comparison_rgb_threshold_both_images":19,"arms_at_keys":measurements,
        "changed_frames_over_one_level":changed,"max_rgb_delta_at_controls":start_and_return,
        "other_motion_controls":motion_deltas,"checked_wave_frames":len(b),"return_equals_idle":True}
    if args.return_phase:
        record.update(return_hand_center_and_wrist_px=median,return_start_frame=start,
                      return_hand_centers_px=dict(zip(versions,path,strict=True)),
                      return_max_hand_step_px=max_step)
    else:
        record.update(wave_01_hand_center_px=median,
                      entry_hand_centers_through_frame_21_px=dict(zip(versions,path,strict=True)),
                      entry_max_hand_step_px=max_step)
    previous.write(out/("wave-return-verification.json" if args.return_phase else "wave-entry-verification.json"),record)
    previous.make_zip(new,args.work/f"{args.target.name}-VTS.zip")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    parser.add_argument("--base",type=Path,default=V24)
    parser.add_argument("--target",type=Path,default=ROOT)
    parser.add_argument("--return-phase",action="store_true")
    parser.add_argument("--allow-peak-delta-px", type=float,
                        help="Maximum change in the whole-arm mean for localized edits.")
    main(parser.parse_args())
