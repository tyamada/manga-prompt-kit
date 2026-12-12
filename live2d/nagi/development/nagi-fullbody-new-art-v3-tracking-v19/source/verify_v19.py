"""Compare the full wave and its y=334 sleeve seam in Cubism Core."""
import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
V18=ROOT.with_name(ROOT.name.removesuffix("19")+"18")
sys.path.insert(0,str(V18/"source"))
from verify_fullbody import previous,keys,read

OUT=ROOT/"preview"
FPS=30
LEAD=.5
TAIL=.6
PROBES=(1.04,1.16,1.25,1.30,1.40,1.50)
SMOKE=("explain","bow","shift")
BG=previous.BG


def crop(image,box,size):
    return Image.fromarray(image).crop(box).resize(size,Image.Resampling.LANCZOS)


def tracks(runtime,key,clock,style):
    motion=read(runtime/"motions"/f"{key}.motion3.json")
    duration=motion["Meta"]["Duration"]
    time=float(np.clip(clock,0,duration))
    u=time/duration
    weight=math.sin(math.pi*u)**2
    a=math.sin(math.tau*u)*weight
    pose={curve["Id"]:previous.preview_runtime.sample(curve,time) for curve in motion["Curves"]}
    return previous.row(**(style|{"ParamAngleX":3.8*a,"ParamAngleY":1.6*a,
         "ParamAngleZ":1.8*math.sin(math.pi*u)*weight,
         "ParamEyeLOpen":1-.78*math.exp(-((u-.39)/.043)**2)*weight,
         "ParamEyeROpen":1-.78*math.exp(-((u-.41)/.043)**2)*weight,
         "ParamEyeBallX":.26*a,"ParamMouthOpenY":.61*weight*math.sin(time*10.1)**2}|pose))


def glow(frame):
    # A continuous positive peak at y=334 is the white split line seen in
    # v18. Use the body and forearm interval from the reported pose.
    center=frame[334,178:354].astype("float32")
    neighbors=(frame[333,178:354].astype("float32")+frame[335,178:354])*.5
    delta=(center-neighbors).mean(axis=1)
    return {"mean_row_peak":round(float(delta.mean()),3),
            "columns_over_six_levels":int(np.count_nonzero(delta>6))}


def sheet(before,after,fonts):
    w,h=232,155
    page=Image.new("RGB",(72+3*w,4*h+71),BG)
    d=ImageDraw.Draw(page)
    d.text((12,10),"瀬尾凪　前腕袖と胴を横切る線の比較",font=fonts[27],fill="#19263b")
    d.text((12,49),"各組の上段がv18、下段がv19。左右とも同じ画角。",font=fonts[18],fill="#19263b")
    for i,a in enumerate(PROBES):
        x=72+i%3*w
        y=71+i//3*2*h
        for j,frames in enumerate((before,after)):
            d.text((x+4,y+j*h+4),f"{a:.2f} 秒",font=fonts[15],fill="#19263b")
            if i%3==0:
                d.text((9,y+j*h+23),f"v{18+j}",font=fonts[18],fill="#19263b")
            im=crop(frames[i],(114,245,367,397),(225,135))
            page.paste(im,(x+3,y+21+j*h))
    page.save(OUT/"v18-v19-wave-sleeve-closeups.png",optimize=True)


def movie(before,after,times,duration,fonts):
    width,height=1076,650
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size",
         f"{width}x{height}","-framerate",str(FPS),"-i","-","-c:v","libx264",
         "-preset","fast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",
         str(OUT/"v18-v19-wave-sleeve-comparison.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for i,images in enumerate(zip(before,after,strict=True)):
            page=Image.new("RGB",(width,height),"#182132")
            d=ImageDraw.Draw(page)
            d.text((15,8),"瀬尾凪「あいさつ」　開始前から待機復帰まで",font=fonts[22],fill="white")
            for j,image in enumerate(images):
                x=12+j*535
                d.text((x+4,43),f"v{18+j}　全身と前腕袖",font=fonts[18],fill="white")
                page.paste(crop(image,(45,30,593,931),(307,505)),(x,72))
                page.paste(crop(image,(87,217,368,435),(211,164)),(x+313,223))
            seconds=times[i]
            phase="開始前" if seconds<0 else "再生中" if seconds<duration else "待機復帰"
            d.text((15,590),f"{phase}　動作開始から {seconds:+.2f} 秒　固定画角",
                   font=fonts[22],fill="white")
            d.text((15,622),"瀬尾凪 / こまいろ日和　CC BY 4.0　Cubism Core ・ 無音",
                   font=fonts[15],fill="white")
            ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Wave comparison video failed")


def shape(frame):
    return np.max(abs(frame.astype("int16")-np.array([244,245,248])),axis=2)>35


def calcs(out,prev):
    footprints=[]
    difference=[]
    for a,b in zip(out,prev,strict=True):
        mask=shape(a)
        # One camera and the same foot centers throughout the sweep.
        feet=[]
        for x0,x1 in ((250,318),(319,403)):
            ys,xs=np.where(mask[836:,x0:x1])
            y=ys.max()
            feet.extend((float(np.median(xs[ys>=y-2])+x0),int(y+836)))
        footprints.append(feet)
        difference.append(int(np.count_nonzero(mask!=shape(b))))
    foot=np.array(footprints)
    return {"foot_xy_at_idle_screen_left_right":foot[0].tolist(),
            "max_foot_drift_xy_screen_left_right":abs(foot-foot[0]).max(axis=0).tolist(),
            "maximum_frame_silhouette_difference_px":max(difference)}


def main(args):
    OUT.mkdir(exist_ok=True)
    previous.ROOT=ROOT
    previous.V12=V18
    before,after,_=previous.package(args.work)
    config=after/(ROOT.name+".vtube.json")
    vts=read(config)
    vts["Name"]="瀬尾凪 全身原画v3 表情・追従 v19"
    vts["ParameterSettings"]=[p for p in vts["ParameterSettings"] if p["OutputLive2D"]!="ParamBreath"]
    previous.write(config,vts)
    fonts=previous.fonts()
    expression=keys(after)["安心して笑う"]
    def render(runtime,rows,name):
        return previous.preview_runtime.render(runtime,rows,args.work,args.work,args.cubism,name)
    duration=read(after/"motions/wave.motion3.json")["Meta"]["Duration"]
    probes=[tracks(after,"wave",a,expression) for a in PROBES]
    p,q=[render(r,probes,f"v19-probes-{i}") for i,r in enumerate((before,after))]
    sheet(p,q,fonts)
    checks={str(a):{"v18":glow(f),"v19":glow(g)} for a,f,g in zip(PROBES,p,q,strict=True)}
    if args.quick:
        print(checks)
        return
    times=[k/FPS-LEAD for k in range(math.ceil((LEAD+duration+TAIL)*FPS)+1)]
    rows=[tracks(after,"wave",a,expression) for a in times]
    old,new=[render(r,rows,f"v19-wave-{i}") for i,r in enumerate((before,after))]
    end=min(i for i,a in enumerate(times) if a>=duration)
    playback={"first_post_frame_equal":bool(np.array_equal(new[0],new[end])),
              "last_frame_equal":bool(np.array_equal(new[0],new[-1])),
              "duration":duration,"fps":FPS,"total_frames":len(times)}
    assert playback["first_post_frame_equal"] and playback["last_frame_equal"]
    playback.update(calcs(new,old))
    movie(old,new,times,duration,fonts)
    untouched=[tracks(after,k,read(after/"motions"/f"{k}.motion3.json")["Meta"]["Duration"]*t,expression)
               for k in SMOKE for t in (0,.25,.5,.75,1)]
    controls=[render(r,untouched,f"v19-smoke-{i}") for i,r in enumerate((before,after))]
    report={"app":"Cubism Core","probe_screen_y":334,"probe_screen_x":[178,353],
            "sleeve_row_measurements":checks,"wave":playback,
            "non_wave":{"motions":SMOKE,"tested":len(untouched),"identical":sum(
                np.array_equal(a,b) for a,b in zip(*controls,strict=True))},
            "motion_files_identical":all((before/"motions"/f.name).read_bytes()==f.read_bytes()
                                           for f in (after/"motions").glob("*.motion3.json")),
            "mac_vtube_studio":"not tested","preparation":read(args.work/"wave-v19-preparation.json")}
    previous.write(OUT/"v19-verification.json",report)
    previous.make_zip(after,args.work/(ROOT.name+"-VTS.zip"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    p.add_argument("--quick",action="store_true")
    main(p.parse_args())
