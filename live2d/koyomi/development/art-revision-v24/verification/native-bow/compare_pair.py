"""Align the native captures on their motion clocks and make a side-by-side review."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[3]
setup=root/"art-revision-v4/verification/original-art-comparison/compare.py"
context={"__file__":str(setup)}
exec(compile(setup.read_text().split("all_poses=[]")[0],str(setup),"exec"),context)
core=context["core"]
FONT=context["FONT"]
capture_dir,destination=map(Path,sys.argv[1:])
destination.mkdir(exist_ok=True,parents=True)
log=json.loads((capture_dir/"api-log.json").read_text())

CAMERA=(640,536)
ANCHORS=(.14,.45,.48,.51,.96,1.43,1.65,1.79,2.10)
# Exclude the window-control icon and fit to the moving upper body.
ARM=(175,40,465,345)
INK="#462a36"


def rgb_frames(video):
    fields=["frame=best_effort_timestamp_time"]
    raw=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_frames","-show_entries",*fields,"-of","json",str(video)]))
    pts=np.array([float(f["best_effort_timestamp_time"]) for f in raw["frames"]])
    frames=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(video),"-an",
        "-vf","setpts=N/60/TB","-fps_mode","passthrough","-enc_time_base","1:60",
        "-pix_fmt","rgb24","-f","rawvideo","-"]),dtype=np.uint8).reshape(-1,CAMERA[1],CAMERA[0],3)
    assert frames.shape[0]==len(pts)
    return pts,frames


def feature(rgb):
    x0,y0,x1,y1=ARM
    field=(rgb[y0:y1,x0:x1,1]<215).astype(np.float32)
    return cv2.resize(field,(30,50),interpolation=cv2.INTER_AREA).ravel()


def visible_bounds(rgb):
    green=rgb[:,:,1]
    foreground=(green<215)
    foreground[:35]=False
    foreground[:,:160]=False
    foreground[:,518:]=False
    y,x=np.nonzero(foreground)
    assert y.max()-y.min()>400
    shoes=np.mean(x[y>y.max()-18])
    return shoes,float(y.min()),float(y.max())


def native_mapping(model,idle):
    left=context["composite"](model.draw({},context["SIZE"],(512,768),512))
    array=np.asarray(left)
    selected=array[:,:,1]<215
    y,x=np.nonzero(selected)
    core_shoes=np.mean(x[y>y.max()-58])
    shoes,top,bottom=visible_bounds(idle)
    scale=(bottom-top)/(y.max()-y.min())
    assert .295<scale<.320
    center=(shoes+(512-core_shoes)*scale,top+(768-y.min())*scale)
    return center,scale*512


def interpolate(sequence,x):
    i=np.floor(x).astype(int)
    portion=(x-i)[:,None]
    return sequence[i]*(1-portion)+sequence[i+1]*portion


def align(run,pts,frames):
    version=run["version"]
    runtime=root/f"art-revision-v{version}/runtime/koyomi-art-revision-v{version}"
    motion=(runtime/"motions/gesture-thanks.motion3.json")
    assert sha256(motion.read_bytes()).hexdigest()==run["bowSha256"]
    doc=json.loads(motion.read_text())
    curves={c["Id"]:core.curve(c["Segments"]) for c in doc["Curves"]}
    model=core.Model(runtime)
    mapping=native_mapping(model,frames[0])
    reference=np.array([feature(np.asarray(context["composite"](model.draw(
        {id:f(t/120) for id,f in curves.items()},CAMERA,*mapping)))) for t in range(266)])
    quiet=pts<.65
    observed=np.array([feature(frame) for frame in frames])
    observed-=observed[quiet].mean(axis=0)
    reference-=reference[0].copy()
    trigger=run["triggerSecAfterReady"]
    origins=np.arange(trigger-.11,trigger+.20,.001)

    def find_origin(begin,end):
        # The same observed frames are used for every candidate in this window.
        selected=(pts>=trigger+begin)&(pts<=trigger+end)
        timestamps=pts[selected]
        target=observed[selected]
        errors=[np.mean(np.abs(target-interpolate(reference,(timestamps-origin)*120)))
                for origin in origins]
        best=int(np.argmin(errors))
        assert 0<best<len(origins)-1,(version,origins[best])
        return float(origins[best]),float(errors[best])

    origin,error=find_origin(.27,1.81)
    rise,_=find_origin(.27,.68)
    return_beat,_=find_origin(1.39,1.81)
    assert max(abs(origin-rise),abs(origin-return_beat))<.050,(version,origin,rise,return_beat)
    return {"version":version,"motionStartSec":origin,"fitAbsoluteError":error,
            "riseAlignmentSec":rise,"returnAlignmentSec":return_beat,
            "sourceFrame":list(CAMERA),"placement":list(mapping[0]),"scale":mapping[1]}


def nearest(pts,t):
    at=int(np.searchsorted(pts,t))
    options=[i for i in (at-1,at) if 0<=i<len(pts)]
    return min(options,key=lambda i:abs(pts[i]-t))


captures=[]
for run in log["captures"]:
    capture=capture_dir/f"bow-v{run['version']}-raw.mp4"
    assert sha256(capture.read_bytes()).hexdigest()==run["captureWindowSha256"]
    pts,frames=rgb_frames(capture)
    result=align(run,pts,frames)
    captures.append((pts,frames,result))


@lru_cache
def font(size):
    return ImageFont.truetype(FONT,size)


def photo(clip,time):
    pts,frames,meta=clip
    index=nearest(pts,meta["motionStartSec"]+time)
    return Image.fromarray(frames[index]),float(pts[index]-meta["motionStartSec"])


canvas=(1360,650)
base=Image.new("RGB",canvas,"#fff8f3")
draw=ImageDraw.Draw(base)
draw.text((24,11),"小坂こよみ　おじぎ　Mac版 VTube Studio",font=font(30),fill=INK)
for i,version in enumerate((23,24)):
    draw.text((24+670*i,51),f"v{version}",font=font(21),fill=INK)
video=destination/"koyomi-bow-v23-v24-vts-native-comparison.mp4"
command=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{canvas[0]}x{canvas[1]}",
         "-r","60","-i","pipe:0","-an","-c:v","libx264","-preset","fast","-crf","18",
         "-pix_fmt","yuv420p","-movflags","+faststart",str(video)]
with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
    for speed in (1,3):
        for i in range(round(2.10*60*speed)+1):
            t=min(2.10,i/(60*speed))
            frame=base.copy()
            for col,clip in enumerate(captures):
                im,_=photo(clip,t)
                frame.paste(im,(24+670*col,80))
            d=ImageDraw.Draw(frame)
            d.text((24,622),f"{'等速' if speed==1 else '1/3倍速'}    {t:.3f}秒",font=font(17),fill=INK)
            d.line((278,635,1315,635),fill="#dfc0ba",width=3)
            d.line((278,635,278+1037*t/2.10,635),fill="#b24f68",width=4)
            process.stdin.write(frame.tobytes())
    process.stdin.close()
    assert process.wait()==0

sheet=Image.new("RGB",(1380,800),"#fff8f3")
d=ImageDraw.Draw(sheet)
d.text((14,9),"Mac版 VTube Studio　おじぎのコマ送り",font=font(24),fill=INK)
for col,t in enumerate((.48,.63,.67,.96,1.24,1.30,1.65)):
    for j,clip in enumerate(captures):
        frame,actual=photo(clip,t)
        assert abs(actual-t)<.026,(clip[2]["version"],t,actual)
        piece=frame.crop((213,30,520,530))
        piece.thumbnail((188,340))
        x,y=col*195+6,50+j*375
        sheet.paste(piece,(x,y+25))
        d.text((x,y),f"v{clip[2]['version']}  {t:.2f}秒",font=font(17),fill=INK)
sheet.save(destination/"native-bow-contact.jpg",quality=95,subsampling=0)


def mask(frame, box):
    x0,y0,x1,y1=box
    return np.asarray(frame)[y0:y1,x0:x1,1]<215


def footprint(frame):
    measured=[]
    for left,right in ((250,368),(368,479)):
        y,x=np.nonzero(mask(frame,(left,420,right,530)))
        assert len(x)>20
        sole_x=x[y>=y.max()-2]+left
        measured.append([round(float(sole_x.mean()),3),int(y.max()+420)])
    return measured


def head(frame):
    y,_=np.nonzero(mask(frame,(200,40,460,195)))
    return int(y.min()+40)


def hand_centers(frame):
    centers=[]
    for left,right in ((250,367),(367,480)):
        rgb=np.asarray(frame)[282:329,left:right].astype(int)
        r,g,b=np.moveaxis(rgb,-1,0)
        y,x=np.nonzero((r>=150)&(g>=122)&(r-g>=14)&(r-g<=79)&(g-b>=8)&(g-b<63))
        centers.append([round(float(x.mean()+left),2),round(float(y.mean()+282),2)] if len(x)>20 else None)
    return centers


checks=[]
for (pts,frames,info),run in zip(captures,log["captures"],strict=True):
    idle,_=photo((pts,frames,info),0)
    base_sole=footprint(idle)
    base_head=head(idle)
    extent=[]
    samples=run["samples"]
    for t in ANCHORS:
        im,actual=photo((pts,frames,info),t)
        sample=min(samples,key=lambda s:abs(s["timeSecAfterReady"]-(info["motionStartSec"]+t)))
        extent.append({"motionTimeSec":t,"capturedFrameSec":round(actual,5),
                       "handSkinCentroidsPx":hand_centers(im),
                       "headDropFromIdlePx":head(im)-base_head,"solePx":footprint(im),
                       "verticalGazeApi":sample["parameters"]["ParamEyeBallY"],
                       "torsoBowApi":sample["parameters"]["ParamRigBowTorso"]})
    drift=max(np.abs(np.subtract(footprint(photo((pts,frames,info),t)[0]),base_sole)).max()
              for t in np.arange(0,2.10,1/60))
    motion_pts = pts - info["motionStartSec"]
    visibility = [(float(t), hand_centers(Image.fromarray(rgb)))
                  for t,rgb in zip(motion_pts,frames,strict=True) if .55 <= t <= 1.40]
    missing = [t for t,hands in visibility if hands == [None,None]]
    either_missing = [t for t,hands in visibility if any(hand is None for hand in hands)]
    if info["version"] == 24:
        assert not either_missing, either_missing
        assert all(all(point is not None for point in part["handSkinCentroidsPx"]) for part in extent), extent
        assert drift < 1, drift
    checks.append({"bothHandsAbsentInCropSec": [round(missing[0],4),round(missing[-1],4)] if missing else [],
                   "bothHandsAbsentFrames":len(missing),"framesCheckedInBend":len(visibility),
                   "eitherHandAbsentFrames":len(either_missing),"version":info["version"],"maximumSoleDriftPx":round(float(drift),3),
                   "restSolePx":base_sole,"frames":extent})
report={"appVersion":log["vTubeStudioVersion"],"recordedWindow":list(CAMERA),"camera":log["frame"],
        "timelineMethod":"Only VTube Studio capture frames appear in the video. Start times are aligned to each bow silhouette.",
        "comparisonVideoSha256":sha256(video.read_bytes()).hexdigest(),
        "sourceCaptures":[clip[2] for clip in captures],"nativeChecks":checks}
(destination/"native-bow-verification.json").write_text(json.dumps(report,indent=2)+"\n")
