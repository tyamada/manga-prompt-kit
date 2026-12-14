"""Verify the protected poses and show the grip change from v7 to v8."""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
V7=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v7")

def source(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

comparison=source("wave_v7_verification",V7/"source"/"verify_v7.py")
edit=source("hand_turn_v8",ROOT/"source"/"prepare_v8.py")
v6=comparison.v6
tracking=comparison.tracking
tracking.ROOT=ROOT


def aligned_masks():
    a,b=[edit.v7.read_painted(name) for name in ("wave-02","wave-03")]
    hands=a[1],b[1]
    wrists=a[0][-1],b[0][-1]
    result={}
    for version,renderer in (("v7",edit.v7.registered_hand),("v8",edit.registered_hand)):
        shapes=[]
        for frame in range(34,42):
            amount=edit.explain.smooth((frame-29)/16)
            rgba=np.asarray(renderer(hands,wrists,np.array([225.,300.]),np.array([225.,229.]),amount))
            mask=rgba[220:300,181:270,3]>=128
            shapes.append(mask)
        frames=list(range(34,42))
        changes=[int(np.logical_xor(a,b).sum()) for a,b in zip(shapes,shapes[1:])]
        result[version]={"frames":frames,"opaque_area_px":[int(shape.sum()) for shape in shapes],
                         "frame_to_frame_changed_px":changes,"peak_changed_px":max(changes)}
    if result["v8"]["peak_changed_px"]>=result["v7"]["peak_changed_px"]:
        raise ValueError("The v8 turn did not distribute the outline change across more frames")
    return result


def hand_sheet(before,after,out):
    samples=(35,36,37,38,39,41)
    img=Image.new("RGB",(1330,515),v6.BG)
    draw=ImageDraw.Draw(img)
    label=v6.label
    label(draw,13,8,"瀬尾凪　あいさつ　手の返しと指の開き",26)
    label(draw,18,55,"前腕の向き・袖口を揃えて、1コマずつ比較",16)
    # All panels use a single camera region and scale.
    box=(25,198,270,482)
    for i,frame in enumerate(samples):
        x=70+i*208
        label(draw,x,89,f"{frame/30:.2f}秒",18)
        for j,(frames,version) in enumerate(((before,"v7"),(after,"v8"))):
            y=126+j*182
            if i==0:
                label(draw,13,y+60,version,20)
            img.paste(v6.crop(frames[frame],box,(150,174)),(x,y))
    img.save(out/"wave-v7-v8-hand-turn-frames.png",optimize=True)


def movie(old,new,out):
    saved=v6.label
    def label(draw,x,y,text,size):
        names={"v5":"v7","v6":"v8","原画02の手首・前腕":"0.97秒の手首を維持",
               "手の輪郭を確認":"2.00秒の戻りを維持"}
        saved(draw,x,y,names.get(text,text),size)
    v6.label=label
    try:
        v6.movie(old,new,out)
    finally:
        v6.label=saved
    (out/"wave-v5-v6-full-run.mp4").replace(out/"wave-v7-v8-full-run.mp4")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=tracking.package(work)
    manifest=tracking.read(work/"manifest.json")
    rows=[tracking.row(ParamNagiTrackingFrame=cel) for cel in manifest["clips"]["wave"]]
    before=tracking.render(V7/"runtime",rows,work,work,args.cubism,"wave-v7")
    after=tracking.render(runtime,rows,work,work,args.cubism,"wave-v8")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    hand_sheet(before,after,out)
    check=comparison.preservation(before,after)
    check["v7_v8_protected_frames_pixel_identical"]=check.pop("v6_v7_protected_frames_pixel_identical")
    check["wrist_aligned_hand_mattes"]=aligned_masks()
    tracking.dump(out/"wave-v8-verification.json",check)
    movie(before,after,out)


if __name__=="__main__":
    main()
