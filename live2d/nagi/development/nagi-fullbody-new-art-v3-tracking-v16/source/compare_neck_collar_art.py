"""Compare Nagi v16 against five registered originals at the fixed Core camera."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

from verify_v16 import ROOT,previous
from prepare_turn_art import get_art

KEYS=(-16,-8,0,8,16)
PROBES=(-11.89,-11.43,-9.75,9.75,11.43,11.89)
ANGLES=tuple(i/2 for i in range(-32,33))+PROBES
BOX=(258,168,389,253)
DETAIL=(290,178,352,226)
MEASURE=(194,200,204,208,212,216,220)
NOTES=(
    (-14,(338,193),"画面右　襟の上に淡い帯"),
    (-11.43,(303,194),"画面左　首と髪の境に短い筋"),
    (9.75,(306,188),"画面左　顎の下に影と細い筋"),
    (11.43,(303,193),"画面左　首の脇に灰色の帯"),
    (11.89,(340,194),"画面右　襟上に淡い帯"),
    (14,(304,192),"画面左　首の縁に淡い筋"),
)
OUT=ROOT/"preview"


def rgb_crop(image,box):
    return Image.fromarray(image).crop(box)


def bounds(frame,y):
    r,g,b=frame[y,284:365].astype("int16").T
    indices=np.where((r>=164)&(r-g>10)&(r-b>20))[0]+284
    if not len(indices):
        return None
    l,h=map(int,indices[[0,-1]])
    return {"left":l,"right":h,"width":h-l,"center":(l+h)*.5}


def get_metrics(frame):
    rows={str(y):bounds(frame,y) for y in MEASURE}
    # Find the base of the V along the skin color that remains near its center.
    last=215
    for y in range(216,233):
        data=bounds(frame,y)
        if data is None or not 315<=data["center"]<=331:
            break
        last=y
    return {"rows":rows,"collar_skin_end_y":last}


def collar_trace(frame):
    shape=[]
    for y in range(200,233):
        edge=bounds(frame,y)
        if edge is not None and 315<=edge["center"]<=331:
            shape.append((y,edge["left"],edge["right"]))
    return shape


def overlay_grid(art,model,fonts):
    w,h=250,170
    page=Image.new("RGB",(84+5*w,3*h+154),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((13,8),"瀬尾凪 v16　5方向の原画と首・襟の比較",font=fonts[27],fill="#19263b")
    d.text((13,48),"橙＝原画　青＝v16　横線＝高さ y=200 の首幅　細線＝襟の内側のV",
           font=fonts[18],fill="#19263b")
    for name,y in (("原画",95),("v16",265),("重ね",435)):
        d.text((10,y+6),name,font=fonts[18],fill="#19263b")
    for i,angle in enumerate(KEYS):
        x=84+i*w
        d.text((x+8,71),f"{angle:+g}°",font=fonts[18],fill="#19263b")
        before,after=rgb_crop(art[angle],BOX),rgb_crop(model[angle],BOX)
        overlay=Image.blend(before,after,.50)
        layer=ImageDraw.Draw(overlay)
        for source,color in ((art[angle],"#c85c24"),(model[angle],"#0878b5")):
            coords=collar_trace(source)
            for j in (1,2):
                layer.line([(c[j]-BOX[0],c[0]-BOX[1]) for c in coords],fill=color,width=1)
            measure=bounds(source,200)
            if measure:
                y=200-BOX[1]+(-1 if color=="#c85c24" else 1)
                layer.line((measure["left"]-BOX[0],y,measure["right"]-BOX[0],y),
                           fill=color,width=1)
        for j,im in enumerate((before,after,overlay)):
            scaled=im.resize((241,156),Image.Resampling.LANCZOS)
            page.paste(scaled,(x+4,94+j*h))
        metrics=[bounds(f,200) for f in (art[angle],model[angle])]
        d.text((x+4,604),f"首幅　原画 {metrics[0]['width']} → v16 {metrics[1]['width']} px",
               font=fonts[15],fill="#19263b")
        ends=[get_metrics(f)["collar_skin_end_y"] for f in (art[angle],model[angle])]
        d.text((x+4,627),f"Vの先端　y={ends[0]} → {ends[1]}",
               font=fonts[15],fill="#19263b")
    page.save(OUT/"v16-neck-collar-five-art-overlays.png",optimize=True)


def intermediate_grid(model,fonts):
    samples=tuple(range(-16,17,2))+(-11.43,9.75,11.43,11.89)
    w,h=166,130
    page=Image.new("RGB",(w*7,h*3+82),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((12,8),"瀬尾凪 v16　途中角度の首と襟",font=fonts[27],fill="#19263b")
    d.text((12,45),"正面から左右端まで。最後の4コマは指摘付近の追加角度。",font=fonts[18],fill="#19263b")
    for i,a in enumerate(samples):
        x,y=i%7*w,72+i//7*h
        d.text((x+6,y),f"{a:+g}°",font=fonts[15],fill="#19263b")
        tile=rgb_crop(model[a],(284,175,361,227)).resize((156,106),Image.Resampling.LANCZOS)
        page.paste(tile,(x+4,y+21))
    page.save(OUT/"v16-neck-collar-intermediate.jpg",quality=93)


def clipped_notes(model,fonts):
    w,h=296,244
    page=Image.new("RGB",(w*3,h*2+71),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((12,8),"瀬尾凪 v16　首脇と襟上に残る跡",font=fonts[27],fill="#19263b")
    d.text((12,44),"丸印は確認箇所。画面の左右で表記。",font=fonts[18],fill="#19263b")
    for i,(a,(px,py),caption) in enumerate(NOTES):
        x,y=i%3*w,68+i//3*h
        d.text((x+8,y+1),f"{a:+g}°",font=fonts[15],fill="#19263b")
        d.text((x+8,y+22),caption,font=fonts[15],fill="#19263b")
        tile=rgb_crop(model[a],DETAIL).resize((248,192),Image.Resampling.NEAREST)
        marker=ImageDraw.Draw(tile)
        xx,yy=(px-DETAIL[0])*4,(py-DETAIL[1])*4
        marker.ellipse((xx-18,yy-15,xx+18,yy+15),outline="#ed5e53",width=3)
        page.paste(tile,(x+10,y+43))
    page.save(OUT/"v16-neck-collar-residual-details.png",optimize=True)


def main(args):
    OUT.mkdir(exist_ok=True)
    data=previous.preview_runtime.render(ROOT/"runtime",[previous.row(ParamAngleX=a) for a in ANGLES],
                                        args.work,args.work,args.cubism,"v16-neck-audit")
    model=dict(zip(ANGLES,data,strict=True))
    art={a:rgb for a,rgb,_ in get_art() if a in KEYS}
    fonts=previous.fonts()
    overlay_grid(art,model,fonts)
    intermediate_grid(model,fonts)
    clipped_notes(model,fonts)
    # Verify whether the center of the neck is one connected skin span at each
    # inspected height. This is not a test of the outer join or linework.
    center_gaps=[]
    for a in ANGLES:
        for y in range(198,205):
            r,g,b=model[a][y,315:330].astype("int16").T
            if not np.all((r>=164)&(r-g>10)&(r-b>20)):
                center_gaps.append([a,y])
    measured=[{"angle":a,"art":get_metrics(art[a]),"v16":get_metrics(model[a])} for a in KEYS]
    report={"method":"640x960 Core, fixed camera, neutral expression and only AngleX changed. "
            "Skin boundary is a color estimate (R >= 164, R-G > 10, R-B > 20). "
            "Width is right x minus left x; V end is the last warm skin row near center.",
            "five_directions":measured,
            "intermediate_checked_angles":list(ANGLES),
            "intermediate_widths_at_y200":{str(a):bounds(model[a],200) for a in ANGLES},
            "center_neck_non_skin_samples_xy315_329_y198_204":center_gaps,
            "visual_notes":[{"angle":a,"center_xy":xy,"note":note} for a,xy,note in NOTES]}
    (OUT/"v16-neck-collar-art-measurements.json").write_text(
        json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print([(m["angle"],m["art"]["rows"]["200"],m["v16"]["rows"]["200"],
            m["art"]["collar_skin_end_y"],m["v16"]["collar_skin_end_y"]) for m in measured])
    print("Center gaps:",center_gaps)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    main(p.parse_args())
