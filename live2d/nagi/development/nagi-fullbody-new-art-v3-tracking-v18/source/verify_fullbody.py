"""Review four v18 animations in Cubism Core with a fixed full-body camera."""
import argparse
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"source"))
from verify_v18 import previous

OLD=ROOT.with_name(ROOT.name.removesuffix("18")+"17")
PUBLIC=ROOT.parent/"nagi-fullbody-temple-v17/runtime/nagi-v17-fullbody"
OUT=ROOT/"verification/fullbody"
POSE="ParamNagiTrackingFrame"
FPS=24
LEAD=.5
TAIL=.625
BG=np.array([244,245,248],dtype=np.int16)
MOTIONS=(
    ("wave","あいさつ","wave","安心して笑う"),
    ("explain","説明","present","少し考える"),
    ("bow","お礼","thanks","微笑む"),
    ("shift","左右の重心移動",None,"少し困る"),
)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def keys(runtime):
    entry=next(runtime.glob("*.model3.json"))
    data=read(entry)["FileReferences"]["Expressions"]
    return {item["Name"]:{p["Id"]:p["Value"] for p in read(runtime/item["File"])["Parameters"]}
            for item in data}


def planned_rows():
    sampler=previous.preview_runtime
    styles=keys(ROOT/"runtime")
    now,neutral,legacy,clips=[],[],[],[]
    for name,label,role,style in MOTIONS:
        animation=read(ROOT/"runtime/motions"/f"{name}.motion3.json")
        earlier=read(PUBLIC/f"gesture-{role}.motion3.json") if role else {"Curves":[],"Meta":{"Duration":0}}
        duration=animation["Meta"]["Duration"]
        earlier_duration=earlier["Meta"]["Duration"]
        count=math.ceil((LEAD+max(duration,earlier_duration)+TAIL)*FPS)+1
        start=len(now)
        mid=round((LEAD+duration*.45)*FPS)
        end=math.ceil((LEAD+duration)*FPS)
        clip={"motion":name,"label":label,"expression":style,"frame":start,"count":count,
              "new_duration":duration,"public_duration":earlier_duration,
              "checkpoints":[0,math.ceil((LEAD+.18)*FPS),mid,end,min(end+8,count-1)]}
        clips.append(clip)
        for i in range(count):
            clock=i/FPS-LEAD
            t=float(np.clip(clock,0,duration))
            u=t/duration
            strength=math.sin(math.pi*u)**2
            face={"ParamAngleX":3.8*math.sin(math.tau*u)*strength,
                  "ParamAngleY":1.6*math.sin(math.tau*u)*strength,
                  "ParamAngleZ":1.8*math.sin(math.pi*u)*strength,
                  "ParamEyeLOpen":1-.78*math.exp(-((u-.39)/.043)**2)*strength,
                  "ParamEyeROpen":1-.78*math.exp(-((u-.41)/.043)**2)*strength,
                  "ParamEyeBallX":.26*math.sin(math.tau*u)*strength,
                  "ParamMouthOpenY":.61*strength*math.sin(t*10.1)**2}
            measured={curve["Id"]:sampler.sample(curve,t) for curve in animation["Curves"]}
            neutral.append(previous.row(**(face|measured)))
            now.append(previous.row(**(styles[style]|face|measured)))
            # Use the older published motion at its own time and keep the
            # same camera and shared tracking inputs for the three old motions.
            old=sampler.BASE|dict.fromkeys(sampler.V17_EXTRA,0.)
            old|={k:v for k,v in face.items() if k in old}
            old|={k:v for k,v in styles[style].items() if k in old and k not in face}
            old_time=float(np.clip(clock,0,earlier_duration))
            old|={curve["Id"]:sampler.sample(curve,old_time) for curve in earlier["Curves"]
                  if curve["Id"] in old}
            legacy.append(old)
    return now,neutral,legacy,clips


def foreground(frame):
    return np.max(abs(frame.astype("int16")-BG),axis=2)>35


def foot(frame,reference,side):
    # The old art may show a different shoe shape. Use each model's own
    # neutral midpoint and measure the lowest segment of its shoe.
    yy,xx=np.where(foreground(frame)[790:])
    take=xx<reference if side=="left" else xx>=reference
    if not np.any(take):
        return None
    x,y=xx[take],yy[take]+790
    floor=int(y.max())
    return [round(float(np.median(x[y>=floor-2])),2),floor]


def motion_metrics(data,base,neutral,control,clips):
    details=[]
    per_frame=[]
    for clip in clips:
        start,count=clip["frame"],clip["count"]
        new=data[start:start+count]
        old=base[start:start+count]
        ref=foreground(new[0])
        yy,xx=np.where(ref[790:])
        mid=int(np.median(xx))
        feet=[[],[]]
        masks=[]
        outfit_deltas=[]
        outside_neck=[]
        start_hold=new[0]
        for k,(frame,comparison) in enumerate(zip(new,old,strict=True)):
            f0=foot(frame,mid,"left")
            f1=foot(frame,mid,"right")
            feet[0].append(f0)
            feet[1].append(f1)
            outline=foreground(frame)
            outline_old=foreground(comparison)
            masks.append(np.count_nonzero(outline!=outline_old))
            delta=np.any(frame!=comparison,axis=-1)
            outfit_deltas.append(int(delta[260:].sum()))
            delta[188:242,274:370]=False
            outside_neck.append(int(delta.sum()))
            per_frame.append([clip["motion"],k,k/FPS,control[start+k][POSE],
                              *f0,*f1,masks[-1],outfit_deltas[-1],outside_neck[-1]])
        checkpoint=[]
        for k in clip["checkpoints"]:
            this=start+k
            # This catches the expressive layer difference against the same
            # body pose, yaw, blink and mouth input with the preset disabled.
            face_roi=(slice(30,300),slice(190,450))
            n=neutral[this][face_roi]
            change=np.count_nonzero(np.any(data[this][face_roi]!=n,axis=-1))
            checkpoint.append({"frame":k,"time_after_trigger_sec":round(k/FPS-LEAD,4),
                               "pose_input_core":control[this][POSE],
                               "expression_effect_pixels":int(change),
                               "left_xy":feet[0][k],"right_xy":feet[1][k],
                               "input":control[this]})
        drift={}
        for side,coords in zip(("screen_left","screen_right"),feet,strict=True):
            arr=np.asarray(coords)
            change=abs(arr-arr[0])
            drift[side]={"xy_at_idle":arr[0].tolist(),"max_x_delta_px":float(change[:,0].max()),
                         "max_y_delta_px":float(change[:,1].max())}
        restored=bool(np.array_equal(start_hold,new[clip["checkpoints"][3]]))
        settled=bool(np.array_equal(start_hold,new[-1]))
        details.append(clip|{"foot_contact":drift,"expression_checkpoints":checkpoint,
                    "max_foreground_outline_difference_from_v17_px":int(max(masks)),
                    "max_difference_below_y260_from_v17_px":max(outfit_deltas),
                    "max_difference_outside_collar_roi_from_v17_px":max(outside_neck),
                    "start_equals_first_post_frame":restored,"start_equals_final_frame":settled})
    return details,per_frame


def alignment(older,newer):
    # Estimate one scale and translation from the two neutral renderings.
    # Then keep this transform fixed for all motions and all phases.
    match=previous.preview_runtime.match_idle_camera
    return match(older,newer)


def framed(frame,dim,affine=None):
    src=Image.fromarray(frame)
    if affine is not None:
        src=src.transform((640,960),Image.Transform.AFFINE,affine,
                          resample=Image.Resampling.BICUBIC,fillcolor=tuple(BG.tolist()))
    return src.resize(dim,Image.Resampling.LANCZOS)


def check_sheet(new,base,clips,fonts):
    w,h=200,285
    page=Image.new("RGB",(105+5*w,8*h+104),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((13,10),"瀬尾凪　全身4動作の入・途中・待機復帰",font=fonts[27],fill="#19263b")
    for i,text in enumerate(("開始前","入り","再生中","終了直後","待機")):
        d.text((112+i*w,57),text,font=fonts[18],fill="#19263b")
    for j,clip in enumerate(clips):
        for model,frame_set in enumerate((base,new)):
            y=81+(j*2+model)*h
            d.text((6,y+7),clip["label"],font=fonts[15],fill="#19263b")
            d.text((6,y+30),f"原画版v{17+model}",font=fonts[15],fill="#19263b")
            for i,k in enumerate(clip["checkpoints"]):
                x=105+i*w
                page.paste(framed(frame_set[clip["frame"]+k],(172,258)),(x+6,y+23))
                d.text((x+9,y+3),f"{k/FPS-LEAD:+.2f} 秒",font=fonts[15],fill="#19263b")
    page.save(OUT/"v18-motion-checkpoints.jpg",quality=91)


def movie(public,base,new,clips,fonts,affine):
    w,h=1200,772
    folder=OUT/"v18-fullbody-comparison.mp4"
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{w}x{h}",
         "-framerate",str(FPS),"-i","-","-c:v","libx264","-preset","fast","-crf","18",
         "-pix_fmt","yuv420p","-movflags","+faststart",str(folder)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for clip in clips:
            start=clip["frame"]
            for k in range(clip["count"]):
                page=Image.new("RGB",(w,h),"#182132")
                d=ImageDraw.Draw(page)
                header=f"{clip['label']}　／　{clip['expression']}　／　開始前から待機復帰まで"
                d.text((12,7),header,font=fonts[22],fill="white")
                for j,arr in enumerate((public,base,new)):
                    x=6+j*398
                    screen=framed(arr[start+k],(394,591),affine if j==0 else None)
                    page.paste(screen,(x,71))
                    name=("公開全身v17","直前開発版v17","新規原画版v18")[j]
                    if j==0 and clip["motion"]=="shift":
                        name+="（待機）"
                    d.text((x+7,43),name,font=fonts[18],fill="white")
                    # Zoom the independently controlled face, to check during
                    # full-body playback that the expression style is retained.
                    crop=screen.crop((122,24,271,167))
                    page.paste(crop.resize((111,106),Image.Resampling.LANCZOS),(x+280,545))
                clock=k/FPS-LEAD
                stage=("開始前" if clock<0 else "再生中" if clock<clip["new_duration"] else "待機復帰")
                d.text((12,684),f"{stage}　動作開始から {clock:+.2f} 秒　Cubism Core / 固定画角",
                       font=fonts[22],fill="white")
                d.text((12,727),"瀬尾凪 / こまいろ日和　CC BY 4.0　　無音・組み合わせ入力での比較",
                       font=fonts[18],fill="white")
                ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Could not write four-motion comparison")


def go(work,cubism):
    OUT.mkdir(parents=True,exist_ok=True)
    controls,neutral,legacy,clips=planned_rows()
    view=previous.preview_runtime
    def render(runtime,rows,tag):
        return view.render(runtime,rows,work,work,cubism,"v18-fullbody-"+tag)
    new=render(ROOT/"runtime",controls,"after")
    base=render(OLD/"runtime",controls,"before")
    public=render(PUBLIC,legacy,"public")
    sample_ids=[clip["frame"]+k for clip in clips for k in clip["checkpoints"]]
    snippets=render(ROOT/"runtime",[neutral[i] for i in sample_ids],"neutral-checkpoints")
    results,per_frame=motion_metrics(new,base,dict(zip(sample_ids,snippets,strict=True)),controls,clips)
    previous.write(OUT/"core-results.json",{"app":"Cubism Core","fps":FPS,
        "camera_input":"simulated inputs, fixed view at 640 x 960","mac_vtube_studio":"not tested",
        "physical_camera":"not tested","physical_microphone":"not tested",
        "comparison_baselines":["nagi-fullbody-temple-v17","nagi-fullbody-new-art-v3-tracking-v17"],
        "public_shift":"no shift motion; show idle with shared face input",
        "motion_results":results})
    with (OUT/"frame-measurements.csv").open("w",encoding="utf8",newline="") as out:
        writer=csv.writer(out)
        writer.writerow(["motion","frame","seconds","pose_input","foot_left_x","foot_left_y","foot_right_x",
                          "foot_right_y","shape_diff_v17_pixels","outfit_diff_y260_v17_pixels",
                          "diff_outside_collar_v17_pixels"])
        writer.writerows(per_frame)
    fonts=previous.fonts()
    check_sheet(new,base,clips,fonts)
    movie(public,base,new,clips,fonts,alignment(public[0],new[0]))
    print([(r["motion"],r["foot_contact"],r["start_equals_first_post_frame"],
            r["start_equals_final_frame"],r["max_difference_below_y260_from_v17_px"])
           for r in results])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    args=p.parse_args()
    go(args.work,args.cubism)
