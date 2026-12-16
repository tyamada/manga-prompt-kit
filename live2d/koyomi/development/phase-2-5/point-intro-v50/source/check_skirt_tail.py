"""Check the skirt in the recorded comparison and all later right-arm drawings."""
import argparse
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw

from audit_transition import MOTION
import point_frame_review as review

SIZE = (640, 800)
BOX = (220, 375, 405, 460)
BEGIN = 6 + 1/60
CONTROL = 5.965, 6.06
ARM = {"UpperSleeveR", "ElbowUnderR", "ForeSleeveR", "CuffR", "FrontCuffR", "FrontForeSleeveR"}
PREFIX = ("FistArmArt", "HandR", "KoyomiPointRise", "PointArmArt")


def recorded_frames(path):
    result = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_frames", "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", str(path)])
    times = np.array([float(d["best_effort_timestamp_time"]) for d in json.loads(result)["frames"]])
    x0,y0,x1,y1=BOX
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-vf",
        f"crop={x1-x0}:{y1-y0}:{x0}:{y0}:exact=1","-fps_mode","passthrough","-enc_time_base","1:600","-pix_fmt","rgb24","-f","rawvideo","-"])
    return times,np.frombuffer(raw,np.uint8).reshape((len(times),y1-y0,x1-x0,3))


def inspect(video, report, output):
    tracks=[]
    for name,record in zip(("before","after"),report["takes"],strict=True):
        start=record["recordingMetrics"]["windows"][1]["voiceOnTimelineSec"]
        times,frames=recorded_frames(video/name/"take-1/native.mp4")
        tracks.append((times-start,frames))
    time,frames=tracks[1]
    middle=frames[(time>=6.10)&(time<=7.10)]
    red,green,blue=np.median(middle,axis=0).transpose(2,0,1)
    # Learn the stable skirt shape from the actual capture, then include its edge.
    navy=(red<100)&(green<100)&(blue>red+10)&(blue>green+3)
    search=cv2.dilate(navy.astype("uint8"),np.ones((5,5),np.uint8))>0
    rr,gg,bb=middle.astype(np.int16).transpose(3,0,1,2)
    permanent_edge=((rr>=100)&(rr-gg>=37)&(rr-bb>=25)&(gg-bb>=-8)&(gg-bb<=26)).mean(axis=0)>.85
    search &= ~permanent_edge
    details=[]
    for t,images in tracks:
        rr,gg,bb=images.astype(np.int16).transpose(3,0,1,2)
        coral=(rr>=100)&(rr-gg>=37)&(rr-bb>=25)&(gg-bb>=-8)&(gg-bb<=26)
        frames_of_interest=(t>=5.95)&(t<=9.55)
        keys=[]
        for frame in np.flatnonzero(frames_of_interest):
            _,_,stats,_=cv2.connectedComponentsWithStats((coral[frame]&search).astype("uint8"))
            largest=max((int(info[-1]) for info in stats[1:]),default=0)
            keys.append({"timeSec":float(t[frame]),"largestCoralRegionPx":largest})
        details.append(keys)
    controls=[row for row in details[0] if CONTROL[0]<=row["timeSec"]<=CONTROL[1] and row["largestCoralRegionPx"]>=3]
    assert controls, "The detector must identify the original fragments in the reference capture"
    tail=[row for row in details[1] if BEGIN<=row["timeSec"]<=9.55]
    times=(6.000,6.017,6.033,6.050,6.10,6.5,6.9,7.15,7.45,7.9,8.35,9.50)
    board=Image.new("RGB",(6*210,4*112+25),"#faf4ee")
    draw=ImageDraw.Draw(board)
    for i,t in enumerate(times):
        column, pair=i%6,i//6
        for row,(name,(pts,images)) in enumerate(zip(("v49","v50"),tracks,strict=True)):
            nearest=int(np.argmin(abs(pts-t)))
            x,y=column*210,(pair*2+row)*112
            board.paste(Image.fromarray(images[nearest]),(x+10,y+21))
            draw.text((x+9,y+3),f"{name} {pts[nearest]:.3f} s", fill="#472536")
    board.save(output/"native-skirt-tail.jpg",quality=96)
    return {"cropPixels":BOX,"controlDetections":controls,"tailFrameCount":len(tail),
            "tailFirstSec":tail[0]["timeSec"],"tailLastSec":tail[-1]["timeSec"],
            "tailCandidates":[row for row in tail if row["largestCoralRegionPx"]>=3],
            "tailMaxRegionPixels":max(row["largestCoralRegionPx"] for row in tail),
            "captureFrames":details}


def inspect_art(adapter, runtime):
    core=review.load_core(adapter)
    model=core.Model(runtime)
    curves=review.motion(core,runtime/MOTION)
    duration=json.loads((runtime/MOTION).read_text())["Meta"]["Duration"]
    examined={}
    n=0
    farthest=None
    lowest_coral=None
    skirt_overlap=[]
    skirt_index=model.names.index("Skirt")
    for tick in range(1444,round(duration*240)+1):
        time=tick/240
        meshes=model.update({key:curve(time) for key,curve in curves.items()})
        n+=1
        skirt = meshes[model.names[skirt_index]] * [512,-512] + review.CENTER
        lo,hi = skirt.min(axis=0)-6,skirt.max(axis=0)+6
        for i,name in enumerate(model.names):
            if model.opac[i]<=.001 or (name not in ARM and not name.startswith(PREFIX)):
                continue
            if i not in examined:
                texture,uv,tri=model.meshes[i]
                x,y=np.rint(uv.min(0)+.5).astype(int)
                w,h=np.rint(np.ptp(uv,axis=0)).astype(int)
                alpha=texture[y:y+h,x:x+w,3]
                count,labels,stats,_=cv2.connectedComponentsWithStats((alpha>0).astype("uint8"))
                biggest=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA])) if count>1 else 0
                ys,xs=np.where((labels>0)&(labels!=biggest))
                colors=texture[ys+y,xs+x].astype(np.int16)
                red,green,blue,alpha=colors.T
                coral=(alpha>=35)&(red>=100)&(red-green>=37)&(red-blue>=25)&(green-blue>=-8)&(green-blue<=26)
                examined[i]=(np.column_stack((xs+x,ys+y)).astype(float),coral,uv,tri[0])
            points,coral,uv,tri=examined[i]
            if points.size:
                affine=cv2.getAffineTransform(uv[tri],(meshes[name][tri]*[512,-512]+review.CENTER).astype("float32"))
                world=points@affine[:,:2].T+affine[:,2]
                bottom=float(world[:,1].max())
                coral_world=world[coral]
                if len(coral_world):
                    low_y=float(coral_world[:,1].max())
                    if lowest_coral is None or low_y>lowest_coral["worldY"]:
                        lowest_coral={"worldY":low_y,"timeSec":time,"drawable":name}
                    if np.any(np.all((coral_world>=lo)&(coral_world<=hi),axis=1)):
                        skirt_overlap.append({"timeSec":time,"drawable":name})
                if farthest is None or bottom>farthest["worldY"]:
                    farthest={"worldY":bottom,"timeSec":time,"drawable":name}
    return {"sampleHz":240,"sampleCount":n,"firstSec":BEGIN,"lastSec":duration,
            "drawablesExamined":len(examined),"lowestDetachedRightArmPixel":farthest,
            "lowestDetachedCoralPixel":lowest_coral,"detachedCoralNearSkirt":skirt_overlap}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("adapter","runtime","video","video_report","output"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    result={"engine":inspect_art(args.adapter,args.runtime),"native":inspect(args.video,json.loads(args.video_report.read_text()),args.output)}
    (args.output/"skirt-tail-results.json").write_text(json.dumps(result,indent=2)+"\n")
    concise={**result["native"]}
    concise.pop("captureFrames")
    concise["tailCandidateCount"]=len(concise["tailCandidates"])
    concise["tailCandidates"]=concise["tailCandidates"][:5]
    print(json.dumps({"engine":result["engine"],"native":concise},indent=2))
