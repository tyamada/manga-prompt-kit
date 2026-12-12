"""Render the v6/v7 greeting comparison and verify the protected frames."""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
V6=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v6")
spec=importlib.util.spec_from_file_location("v6_verification",V6/"source"/"verify_v6.py")
v6=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v6)
tracking=v6.tracking
tracking.ROOT=ROOT


def details(old,new,out):
    img=Image.new("RGB",(1324,858),v6.BG)
    draw=ImageDraw.Draw(img)
    label=v6.label
    label(draw,15,8,"瀬尾凪　あいさつ　原画02〜03と前腕袖・指先の比較",25)
    box=(32,168,337,466)
    for i,number in enumerate((2,3)):
        x=17+i*327
        art,_=v6.audit.body_image(f"wave-{number:02d}")
        label(draw,x,50,f"原画 {number:02d}",19)
        img.paste(v6.crop(art,box,(302,295)),(x,80))
    label(draw,690,74,"原画02の手は腰側。原画03は手を開いて上げた姿勢。",16)
    label(draw,690,118,"下段は、その間の3時点を同じ画角で比較。",16)
    for i,index in enumerate((36,39,42)):
        x=14+i*436
        label(draw,x,404,f"{index/30:.2f}秒",20)
        for j,(source,version) in enumerate(((old,"v6"),(new,"v7"))):
            xx=x+j*217
            label(draw,xx+4,446,version,17)
            img.paste(v6.crop(source[index],box,(208,203)),(xx,477))
    label(draw,15,825,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
    img.save(out/"wave-02-03-sleeve-and-fingers.png",optimize=True)


def preservation(old,new):
    protected=(0,29,60,len(old)-1)
    exact={str(index):bool(np.array_equal(old[index],new[index])) for index in protected}
    if not all(exact.values()):
        raise ValueError(f"Protected frames changed: {exact}")
    if not np.array_equal(new[0],new[-1]):
        raise ValueError("The wave failed to return to idle")
    changes={}
    for i,(a,b) in enumerate(zip(old,new,strict=True)):
        diff=np.max(abs(a.astype(np.int16)-b.astype(np.int16)),axis=2)>4
        if np.any(diff):
            y,x=np.where(diff)
            changes[i]={"seconds":i/30,"bounds_xyxy":[int(x.min()),int(y.min()),int(x.max()),int(y.max())]}
    if not changes or not set(changes).issubset(range(31,44)):
        raise ValueError(f"Unexpected edited frames: {list(changes)}")
    return {"wave_frames":len(new),"v6_v7_protected_frames_pixel_identical":exact,
            "returns_to_idle":True,"changed_frames":changes}


def comparison_movie(old,new,out):
    real_label=v6.label
    def label(draw,x,y,text,size):
        mapping={"v5":"v6","v6":"v7","原画02の手首・前腕":"原画02の手首を維持",
                 "手の輪郭を確認":"戻りの手の輪郭を維持"}
        real_label(draw,x,y,mapping.get(text,text),size)
    v6.label=label
    try:
        v6.movie(old,new,out)
    finally:
        v6.label=real_label
    (out/"wave-v5-v6-full-run.mp4").replace(out/"wave-v6-v7-full-run.mp4")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=tracking.package(work)
    manifest=tracking.read(work/"manifest.json")
    rows=[tracking.row(ParamNagiTrackingFrame=cel) for cel in manifest["clips"]["wave"]]
    old=tracking.render(V6/"runtime",rows,work,work,args.cubism,"wave-v6")
    new=tracking.render(runtime,rows,work,work,args.cubism,"wave-v7")
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    details(old,new,out)
    result=preservation(old,new)
    tracking.dump(out/"wave-v7-verification.json",result)
    comparison_movie(old,new,out)


if __name__=="__main__":
    main()
