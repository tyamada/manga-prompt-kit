"""Render v13/v14 at one scale and check foreground continuity at the old cuts."""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
V13 = ROOT.with_name(ROOT.name.removesuffix("14")+"13")
sys.path.insert(0, str(V13/"source"))
import verify_turn as previous

FACE = (210,44,436,221)
COLLAR = (293,221,353,251)
LEFT_TEMPLE = (241,112,300,186)
RIGHT_TEMPLE = (343,112,405,186)
CUTS = tuple(i-.25 for i in range(-14,15,4))
FPS = 15
DURATION = 5
OUT = ROOT/"preview"


def crop(frame, rect):
    x0,y0,x1,y1=rect
    return np.asarray(frame[y0:y1,x0:x1])


def pair_metrics(frames, rect):
    a,b=(crop(frame,rect).astype("int16") for frame in frames)
    change=np.max(np.abs(a-b),axis=-1)
    first=np.max(abs(a-[244,245,248]),axis=2)>24
    last=np.max(abs(b-[244,245,248]),axis=2)>24
    return {"pixels_over_14_rgb":int((change>14).sum()),
            "mean_rgb_distance":round(float(change.mean()),3),
            "silhouette_difference":int(np.logical_xor(first,last).sum())}


def comparison_sheet(old,new,fonts):
    w,h=160,154
    page=Image.new("RGB",(w*len(CUTS)+80,4*h+68),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((10,10),"瀬尾凪　v13で切り替わりが目立った8か所",font=fonts[22],fill="#19263b")
    label=("v13 直前","v13 直後","v14 直前","v14 直後")
    for j,l in enumerate(label):
        d.text((6,72+j*h),l,font=fonts[15],fill="#19263b")
    for i,a in enumerate(CUTS):
        x=78+i*w
        d.text((x+8,43),f"{a:+.2f}°",font=fonts[15],fill="#19263b")
        for j,frame in enumerate((*old[2*i:2*i+2],*new[2*i:2*i+2])):
            tile=Image.fromarray(crop(frame,(208,44,437,264))).resize((155,149),Image.Resampling.LANCZOS)
            page.paste(tile,(x,66+j*h))
    page.save(OUT/"v13-v14-hair-ear-collar-handoffs.jpg",quality=92)


def collar_sheet(baseline,current,poses,fonts):
    w,h=181,134
    page=Image.new("RGB",(w*len(poses)+76,2*h+64),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((10,9),"瀬尾凪　あご・首・襟の比較",font=fonts[22],fill="#19263b")
    for j,label in enumerate(("v13","v14")):
        d.text((9,70+j*h),label,font=fonts[18],fill="#19263b")
    for i,p in enumerate(poses):
        x=76+i*w
        d.text((x+8,42),f"X {p[0]:+g}°  Z {p[1]:+g}°",font=fonts[15],fill="#19263b")
        for j,f in enumerate((baseline[i],current[i])):
            tile=Image.fromarray(crop(f,(243,144,405,260))).resize((177,127),Image.Resampling.LANCZOS)
            page.paste(tile,(x,62+j*h))
    page.save(OUT/"v13-v14-neck-collar.jpg",quality=93)


def make_video(before,after,fonts,shots,angles):
    width,height=914,570
    content=(203,37,442,308)
    command=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo",
             "-pix_fmt","rgb24","-s",f"{width}x{height}","-framerate",str(FPS),"-i","-",
             "-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",
             str(OUT/"v13-v14-six-expression-turns.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as ff:
        for i,(old,new) in enumerate(zip(before,after,strict=True)):
            page=Image.new("RGB",(width,height),"#182132")
            d=ImageDraw.Draw(page)
            d.text((16,8),"瀬尾凪　v13 / v14　同じ画角の左右往復",font=fonts[22],fill="white")
            for j,(version,f) in enumerate(zip(("v13","v14"),(old,new),strict=True)):
                x=j*454+14
                roi=Image.fromarray(crop(f,content))
                page.paste(roi.resize((426,483),Image.Resampling.LANCZOS),(x,47))
                d.text((x+13,55),version,font=fonts[18],fill="#182132")
            d.text((17,540),f"{shots[i]}　角度X {angles[i]:+.2f}°　瀬尾凪 / こまいろ日和　CC BY 4.0",
                   font=fonts[18],fill="white")
            ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Could not encode v13/v14 comparison")


def verify(args):
    OUT.mkdir(exist_ok=True)
    palette=previous.fonts()
    previous.ROOT=ROOT
    previous.V12=V13
    base,new,expressions=previous.package(args.work)
    def render(runtime, rows, tag):
        return previous.preview_runtime.render(runtime,rows,args.work,args.work,args.cubism,tag)

    row=previous.row
    samples=[row(ParamAngleX=cut+d) for cut in CUTS for d in (-.025,.025)]
    old_handoffs,new_handoffs=(
        render(model,samples,"v14-handoffs-"+tag)
        for model,tag in ((base,"v13"),(new,"v14"))
    )
    comparison_sheet(old_handoffs,new_handoffs,palette)
    offsets=np.linspace(-.5,.5,9)
    neighborhood=[row(ParamAngleX=cut+d) for cut in CUTS for d in offsets]
    neighboring=[
        render(model,neighborhood,"v14-neighborhood-"+tag)
        for model,tag in ((base,"v13"),(new,"v14"))
    ]
    results=[]
    for i,cut in enumerate(CUTS):
        fixed=[frames[2*i:2*i+2] for frames in (old_handoffs,new_handoffs)]
        entry={"original_cut_degrees":cut}
        for j,key in enumerate(("v13","v14")):
            start=i*len(offsets)
            frames=neighboring[j][start:start+len(offsets)]
            entry[key]={"cut":pair_metrics(fixed[j],FACE),
                        "left_temple":pair_metrics(fixed[j],LEFT_TEMPLE),
                        "right_temple":pair_metrics(fixed[j],RIGHT_TEMPLE),
                        "peak_neighbor_rgb_change":max(
                            pair_metrics(frames[k:k+2],FACE)["mean_rgb_distance"]
                            for k in range(len(frames)-1))}
        results.append(entry)

    neck_poses=[(-16,0),(-9.75,0),(0,0),(9.75,0),(16,0),(-11,-13),(11,13)]
    neck_inputs=[row(ParamAngleX=x,ParamAngleZ=z,ParamAngleY=4 if z else 0) for x,z in neck_poses]
    neck_frames=[render(model,neck_inputs,"v14-neck-"+tag)
                 for model,tag in ((base,"v13"),(new,"v14"))]
    collar_sheet(*neck_frames,neck_poses,palette)
    stable_clothes=int(sum(np.array_equal(crop(frame,COLLAR),crop(neck_frames[1][2],COLLAR))
                           for frame in neck_frames[1]))

    if args.quick:
        print(json.dumps({"handoffs":results,"collar_equal_count":stable_clothes},ensure_ascii=False))
        return

    hold_angles=(0,-16,0,16,0)
    returning=render(new,[row(ParamAngleX=a,**expr) for expr in expressions.values()
                         for a in hold_angles],"v14-returns")
    checks={}
    for i,label in enumerate(previous.LABELS):
        first,left,right=returning[i*5],returning[i*5+2],returning[i*5+4]
        checks[label]={"left_return_identical":bool(np.array_equal(first,left)),
                       "right_return_identical":bool(np.array_equal(first,right))}
        assert all(checks[label].values())

    motion=[]
    shots=[]
    angles=[]
    per=DURATION*FPS+1
    for label,expr in zip(previous.LABELS,expressions.values(),strict=True):
        for i in range(per):
            t=i/(per-1)
            x=-16*math.sin(math.tau*t) if i not in (0,per//2,per-1) else 0.
            blend=math.sin(math.tau*t)**2
            values=expr|{"ParamAngleX":x,"ParamEyeBallX":.38*math.sin(math.tau*t),
                         "ParamEyeLOpen":1-.97*math.exp(-((t-.21)/.027)**2),
                         "ParamEyeROpen":1-.97*math.exp(-((t-.73)/.027)**2),
                         "ParamMouthOpenY":.59*blend*math.sin(t*31)**2}
            motion.append(row(**values))
            shots.append(label)
            angles.append(x)
    compare=[render(model,motion,"v14-turn-"+tag) for model,tag in ((base,"v13"),(new,"v14"))]
    make_video(*compare,palette,shots,angles)
    owner=subprocess.check_output([str(args.cubism/"jre/bin/java.exe"),
        "-Djava.library.path="+str(args.cubism/"dll64"),"-cp",
        str(args.work)+";"+str(args.cubism/"lib/Live2DCubismCore.jar"),"VerifyTurn",
        str(new/(ROOT.name+".moc3"))],text=True)
    previous.write(OUT/"v14-verification.json",{"app":"Cubism Core",
        "mac_vtube_studio":"not tested", "expression_returns":checks,
        "draw_ownership_conditions":int(owner.strip().splitlines()[-1]),
        "collar_equal_to_front":stable_clothes, "collar_test_count":len(neck_poses),
        "collar_region":COLLAR, "handoffs":results,
        "fps":FPS, "comparison_frames":len(motion)})
    previous.make_zip(new,args.work/(ROOT.name+"-VTS.zip"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    p.add_argument("--quick",action="store_true")
    verify(p.parse_args())
