"""Package v115 and compare both versions under the exact v114 input tracks."""
import argparse
from pathlib import Path
from shutil import copy2,copytree
import sys
import uuid
from zipfile import ZIP_DEFLATED, ZipFile

import cv2
import numpy as np
from PIL import Image, ImageDraw

from prepare_v115 import DEV, make_sheets, mask_image, overlay, rgb, save_rgb
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v114/source"))
import verify_v114 as previous_video
from package_v114 import CLIP, read, schedule, write

OLD = "nagi-fullbody-new-art-v3-tracking-v114"
NEW = "nagi-fullbody-new-art-v3-tracking-v115"


def package(base,work,out):
    runtime=out/"runtime"
    copytree(base,runtime,dirs_exist_ok=True,ignore=lambda _,names:[name for name in names if name.startswith(OLD)])
    model=read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"]=f"{NEW}.moc3"
    write(runtime/f"{NEW}.model3.json",model)
    cfg=read(base/f"{OLD}.vtube.json")
    cfg["Name"]=cfg["Name"].removesuffix("114")+"115"
    cfg["ModelID"]=uuid.uuid5(uuid.NAMESPACE_DNS,NEW).hex
    cfg["FileReferences"]["Model"]=f"{NEW}.model3.json"
    write(runtime/f"{NEW}.vtube.json",cfg)
    copy2(work/f"{NEW}.moc3",runtime)
    for name in model["FileReferences"]["Textures"]:
        copy2(work/name,runtime)
    with ZipFile(work/f"{NEW}-VTS.zip","w",ZIP_DEFLATED,compresslevel=4) as zipfile:
        for path in sorted(runtime.rglob("*")):
            if path.is_file():
                zipfile.write(path, Path(NEW)/path.relative_to(runtime))
    copy2(work/f"{NEW}-VTS.zip",out/f"{NEW}-VTS.zip")
    return runtime


def board(before, after, f):
    result=Image.new("RGB",previous_video.SIZE,previous_video.BG)
    draw=ImageDraw.Draw(result)
    key,_=previous_video.stage(f)
    font=previous_video.font
    ink=previous_video.INK
    title=previous_video.CAPTIONS.get(key,"表情・まばたき・口")
    draw.text((23,13),f"瀬尾凪　{title}　{f/30:.2f} 秒",font=font(30),fill=ink)
    draw.text((25,60),"同一画角　左 v114 ／ 右 v115　波音リツの音声と口形は共通の0秒から",font=font(18),fill=ink)
    for i,(frame,label) in enumerate(((before,"v114 修正前"),(after,"v115 修正後"))):
        x=19+i*711
        draw.text((x+11,98),label,font=font(24),fill=ink)
        model=Image.fromarray(frame)
        full=previous_video.crop(model,previous_video.FULL,378,634)
        close=previous_video.crop(model,previous_video.DETAILS[key],318,407)
        result.paste(full,(x+(379-full.width)//2,132))
        result.paste(close,(x+379+(318-close.width)//2,222))
    draw.line((719,103,719,770),fill="#bcc7d1")
    draw.text((23,781),"瀬尾凪 / こまいろ日和 / CC BY 4.0（映像）　VOICEVOX:波音リツ",font=font(16),fill=ink)
    return result


def region_metrics(frames):
    result={}
    for index,(key,start) in enumerate(previous_video.STAGES):
        stop=previous_video.STAGES[index+1][1] if index+1<len(previous_video.STAGES) else 495
        l,t,r,b=previous_video.DETAILS[key]
        values=[]
        for data in frames:
            area=data[start:stop,t:b:3,l:r:3].astype(np.int16)
            diffs=np.abs(np.diff(area,axis=0)).mean(axis=(1,2,3))
            values.append({"p95":round(float(np.percentile(diffs,95)),3),"max":round(float(diffs.max()),3),
                           "max_at_s":round((start+int(diffs.argmax())+1)/30,3)})
        result[key]=values
    return result


def distance(a,b,boxes):
    # Compare local antialiased line detail on both sides of a boundary.
    va,vb=[cv2.Canny(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY),46,110)>0 for x in (a,b)]
    select=np.zeros_like(va)
    for x,y,r,bot in boxes:
        select[y:bot,x:r]=True
    scores=[]
    for x,y in ((va,vb),(vb,va)):
        if not np.any(x&select):
            continue
        delta=cv2.distanceTransform(np.uint8(~y),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
        scores.append(np.minimum(delta[x&select],16).mean())
    return round(float(np.mean(scores)),3) if scores else None


def comparison(work, out, before, runtime, voice, cubism):
    from prepare_v115 import ARM, BOW, TURN, feature_boxes
    scratch=work/"compare"
    scratch.mkdir(exist_ok=True)
    rows=schedule(before)
    render=previous_video.previous.preview_runtime.render
    frames=[render(model,rows,scratch,work,cubism,label)
            for model,label in ((before,"continuity-v114"),(runtime,"continuity-v115"))]
    assert (before/"motions"/CLIP).read_bytes()==(runtime/"motions"/CLIP).read_bytes()
    assert all((runtime/"motions"/p.name).read_bytes()==p.read_bytes()
               for p in (before/"motions").glob("*.json"))
    fit=out/"art-fit"
    meta=read(fit/"alignment.json")
    art_boards={}
    targets=[]
    for pose in meta["poses"]:
        f=pose["frame"]
        ident=f"f{f:03}"
        art=rgb(fit/"registered"/f"{ident}.png")
        a,b=(data[f] for data in frames)
        # Stack the two registered overlays side-by-side, with the same full crop.
        art_boards[f]=np.hstack([overlay(a,art),overlay(b,art)])
        boxes=({"wave":ARM,"explain":ARM,"bow":BOW}.get(pose["motion"],TURN)|feature_boxes(pose["crown_delta_px"],pose["yaw"])).values()
        targets.append({"frame":f,"seconds":f/30,"edge_distance_px":[distance(x,art,boxes) for x in (a,b)],
                        "changed_pixels":int(np.any(a!=b,axis=2).sum())})
    overlays=fit/"model-overlay"
    overlays.mkdir(exist_ok=True)
    for f,image in art_boards.items():
        save_rgb(overlays/f"f{f:03}.png",image)
    # Build sheets using the existing full-frame layout for v115 only. The
    # full-sized PNGs include both v114 and v115 overlays.
    make_sheets(overlays,meta["groups"],{f:im[:,640:] for f,im in art_boards.items()},
                "v115 と途中原画　青＝v115　桃＝途中原画")
    preview=out/"preview"
    for f in (60,132,235,423,470):
        board(*[data[f] for data in frames],f).save(preview/f"frame-{f:03}.jpg",quality=92)
    previous_video.board=board
    path=preview/"v114-v115-continuity-ritsu.mp4"
    previous_video.make_video(path,voice,*frames)
    same_feet=all(np.array_equal(a[835:],b[835:]) for a,b in zip(*frames,strict=True))
    idle_return=[bool(np.array_equal(data[0],data[-1])) for data in frames]
    result={"frames":len(rows),"fps":30,"motion_and_input_curves_identical":True,
            "feet_pixels_identical":same_feet,"return_to_idle_identical":idle_return,
            "adjacent_frame_delta":region_metrics(frames),"art_comparisons":targets,
            "audio":previous_video.compare_audio(path,voice)}
    write(preview/"verification.json",result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","work","out","voice","cubism"):
        parser.add_argument(arg,type=Path)
    opts=parser.parse_args()
    runtime=package(opts.base,opts.work,opts.out)
    comparison(opts.work,opts.out,opts.base,runtime,opts.voice,opts.cubism)
