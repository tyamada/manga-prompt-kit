"""Measure the v15 face correction and render the six-expression comparison."""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from prepare_v15 import V14, ROOT
sys.path.insert(0,str(V14/"source"))
from compare_face_outline import BANDS, contour
from verify_v14 import previous

OUT=ROOT/"preview"
COLORS=("#c54f23","#0878b5","#19753f")
FRAME=(252,145,385,201)
FPS=15
SECONDS=5


def crop(frame,rect):
    a,b,c,d=rect
    return frame[b:d,a:c]


def raster(frame,version,scale):
    im=Image.fromarray(crop(frame,FRAME))
    im=im.resize((im.width*scale,im.height*scale),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    for y in BANDS:
        py=(y-FRAME[1])*scale
        d.line((0,py,im.width,py),fill="white",width=1)
    outline,record=contour(frame)
    shift=np.array(FRAME[:2])
    for xy,xy2 in zip(outline,np.roll(outline,-1,axis=0),strict=True):
        if min(xy[1],xy2[1])>151:
            d.line((*((xy-shift)*scale),*((xy2-shift)*scale)),fill=COLORS[version],width=2)
    return im,record


def overlay(before,after,targets,fonts):
    w,h=1164,490
    board=Image.new("RGB",(w,h),previous.BG)
    d=ImageDraw.Draw(board)
    d.text((12,8),"瀬尾凪　±9.75°の頬と顎先",font=fonts[27],fill="#19263b")
    for x,label,color in zip((13,130,248),("v14の輪郭","v15の輪郭","隣接する原画から求めた位置"),
                             COLORS,strict=True):
        d.text((x,48),label,font=fonts[18],fill=color)
    results={}
    for i,angle in enumerate((-9.75,9.75)):
        result={}
        key=targets["targets"][str(angle)]
        goal=np.asarray(key["reference_bands"])
        tip=np.asarray(key["reference_chin"])
        for j,frames in enumerate((before,after)):
            x=12+572*i+280*j
            d.text((x,90),f"{angle:+g}°　v{14+j}",font=fonts[22],fill=COLORS[j])
            image,metrics=raster(frames[i],j,2)
            g=ImageDraw.Draw(image)
            points=[]
            for y,edges in zip(BANDS,goal,strict=True):
                for edge in edges:
                    points.append((edge,y))
            for xx,yy in [*points,tip]:
                dx,dy=(xx-FRAME[0])*2,(yy-FRAME[1])*2
                g.ellipse((dx-3,dy-3,dx+3,dy+3),fill=COLORS[2])
            board.paste(image,(x,127))
            cx,cy=metrics["chin_xy"]
            d.text((x,254),f"顎先 ({cx:g}, {cy:g})",font=fonts[18],fill=COLORS[j])
            bands=np.asarray([metrics["bands_left_right"][str(y)] for y in BANDS])
            result[f"v{14+j}"]=metrics|{
                "cheek_mean_abs_error_px":round(float(abs(bands-goal).mean()),3),
                "chin_distance_to_target_px":round(float(np.linalg.norm([cx,cy]-tip)),3)}
        nums=key["originals"]
        d.text((12+572*i,287),f"基準原画 {nums[0]:+g}°・{nums[1]:+g}°　顎先 ({tip[0]:.1f}, {tip[1]:.1f})",
               font=fonts[15],fill=COLORS[2])
        for j,y in enumerate(BANDS):
            l,r=goal[j]
            b=result["v14"]["bands_left_right"][str(y)]
            a=result["v15"]["bands_left_right"][str(y)]
            d.text((12+572*i,329+j*37),
                   f"高さ y={y}　原画目安 {r-l:.1f} px ／ v14 {b[1]-b[0]} px ／ v15 {a[1]-a[0]} px",
                   font=fonts[18],fill="#19263b")
        results[str(angle)]=result
    d.text((12,456),"640×960 pxの同じ画角。輪郭は見えている明るい肌の境界を計測。",
           font=fonts[15],fill="#19263b")
    board.save(OUT/"v14-v15-cheek-chin-overlay.png",optimize=True)
    return results


def video(old,current,fonts,labels,angles):
    width,height=914,570
    box=(203,37,442,308)
    command=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo",
             "-pix_fmt","rgb24","-s",f"{width}x{height}","-framerate",str(FPS),"-i","-",
             "-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",
             str(OUT/"v14-v15-six-expression-turns.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as ff:
        for i,(before,after) in enumerate(zip(old,current,strict=True)):
            page=Image.new("RGB",(width,height),"#182132")
            d=ImageDraw.Draw(page)
            d.text((16,8),"瀬尾凪　v14 / v15　同じ画角の左右往復",font=fonts[22],fill="white")
            for j,(label,f) in enumerate(zip(("v14","v15"),(before,after),strict=True)):
                x=j*454+14
                roi=Image.fromarray(crop(f,box)).resize((426,483),Image.Resampling.LANCZOS)
                page.paste(roi,(x,47))
                d.text((x+13,55),label,font=fonts[18],fill="#182132")
            d.text((17,540),f"{labels[i]}　角度X {angles[i]:+.2f}°　瀬尾凪 / こまいろ日和　CC BY 4.0",
                   font=fonts[18],fill="white")
            ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Comparison video export failed")


def main(args):
    OUT.mkdir(exist_ok=True)
    previous.ROOT=ROOT
    previous.V12=V14
    base,new,expressions=previous.package(args.work)
    fonts=previous.fonts()
    def render(runtime,rows,tag):
        return previous.preview_runtime.render(runtime,rows,args.work,args.work,args.cubism,tag)
    row=previous.row
    targets=json.loads((args.work/"outline-targets.json").read_text(encoding="utf8"))
    key_angles=(-9.75,9.75,-16,0,16)
    fixed=[render(model,[row(ParamAngleX=a) for a in key_angles],f"v15-still-{i}")
           for i,model in enumerate((base,new))]
    adjustments=overlay(*fixed,targets,fonts)
    anchors={str(a):bool(np.array_equal(fixed[0][i],fixed[1][i])) for i,a in enumerate(key_angles) if i>=2}
    assert all(anchors.values())
    # Sample each 0.25° texture handoff around both corrected regions, at
    # half-frame angular increments, including the old v13 cut locations.
    values=np.arange(-11.,-8.5+.01,.125)
    seq=np.r_[values,-values[::-1]]
    sweep=[render(model,[row(ParamAngleX=a) for a in seq],f"v15-sweep-{i}")
           for i,model in enumerate((base,new))]
    continuity={}
    for i,side in enumerate(("left","right")):
        results={}
        for j,frames in enumerate(sweep):
            poses=frames[i*len(values):(i+1)*len(values)]
            xy=np.array([contour(f)[1]["chin_xy"] for f in poses])
            delta=np.abs(np.diff(xy,axis=0))
            results[f"v{14+j}"]={"peak_xy_px":delta.max(axis=0).tolist(),
                                   "peak_distance_px":round(float(np.linalg.norm(delta,axis=1).max()),3),
                                   "chin_xy":xy.tolist()}
        continuity[side]=results
    report={"app":"Cubism Core","anchors_unchanged":anchors,"reference":targets,
            "same_angle":adjustments,"motion_chin_step_0125_degrees":continuity,
            "sweep_angles_by_side":{"left":values.tolist(),"right":(-values[::-1]).tolist()}}
    if args.quick:
        print(json.dumps(report,ensure_ascii=False))
        return

    turn=(0,-16,0,16,0)
    result=render(new,[row(ParamAngleX=a,**e) for e in expressions.values() for a in turn],"v15-returns")
    returns={}
    for i,label in enumerate(previous.LABELS):
        start,left,right=(result[i*5+k] for k in (0,2,4))
        returns[label]={"left_return_identical":bool(np.array_equal(start,left)),
                        "right_return_identical":bool(np.array_equal(start,right))}
        assert all(returns[label].values())

    controls=[]
    labels=[]
    angles=[]
    per=SECONDS*FPS+1
    for label,style in zip(previous.LABELS,expressions.values(),strict=True):
        for i in range(per):
            t=i/(per-1)
            x=-16*math.sin(math.tau*t) if i not in (0,per//2,per-1) else 0.
            wave=math.sin(math.tau*t)
            controls.append(row(**(style|{"ParamAngleX":x,"ParamEyeBallX":.38*wave,
                         "ParamEyeLOpen":1-.97*math.exp(-((t-.21)/.027)**2),
                         "ParamEyeROpen":1-.97*math.exp(-((t-.73)/.027)**2),
                         "ParamMouthOpenY":.59*wave**2*math.sin(t*31)**2})))
            labels.append(label)
            angles.append(x)
    recordings=[render(model,controls,f"v15-video-{i}") for i,model in enumerate((base,new))]
    video(*recordings,fonts,labels,angles)
    owner=subprocess.check_output([str(args.cubism/"jre/bin/java.exe"),
        "-Djava.library.path="+str(args.cubism/"dll64"),"-cp",
        str(args.work)+";"+str(args.cubism/"lib/Live2DCubismCore.jar"),"VerifyTurn",
        str(new/(ROOT.name+".moc3"))],text=True)
    report.update(expression_returns=returns,draw_ownership_conditions=int(owner.strip().splitlines()[-1]),
                  preview_frames=len(controls),fps=FPS,mac_vtube_studio="not tested")
    previous.write(OUT/"v15-verification.json",report)
    previous.make_zip(new,args.work/(ROOT.name+"-VTS.zip"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    p.add_argument("--quick",action="store_true")
    main(p.parse_args())
