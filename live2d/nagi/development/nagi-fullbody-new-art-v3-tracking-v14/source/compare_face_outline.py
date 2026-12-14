"""Compare the visible cheek and jaw contours in the v13/v14 Core frames."""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"source"))
from verify_v14 import previous

X0,Y0,X1,Y1=252,151,385,195
BANDS=(163,171,178)
ANGLES=(-16,-9.75,0,9.75,16)
CUTS={-10.25:1,9.75:6}
COLORS=("#cf4c17","#087bba")
OUT=ROOT/"preview"


def frames(work,series,version,count):
    return np.memmap(work/f"v14-{series}-v{version}.rgb",mode="r",
                     dtype=np.uint8,shape=(count,960,640,3))


def contour(frame):
    r,g,b=frame[Y0:Y1,X0:X1].astype("int16").transpose(2,0,1)
    skin=((r>=224)&(r-b>18)&(g>145)).astype("uint8")
    count,ids,stats,_=cv2.connectedComponentsWithStats(skin)
    if count<2:
        raise ValueError("No visible face skin")
    mask=ids==int(np.argmax(stats[1:,cv2.CC_STAT_AREA])+1)
    paths,_=cv2.findContours(mask.astype("uint8"),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    path=max(paths,key=cv2.contourArea).reshape(-1,2)+[X0,Y0]
    yy,xx=np.where(mask)
    bottom=yy.max()
    bands={}
    for y in BANDS:
        x=np.flatnonzero(mask[y-Y0])+X0
        bands[str(y)]=[int(x[0]),int(x[-1])]
    return path,{"bands_left_right":bands,
                 "chin_xy":[float(np.median(xx[yy>=bottom-1])+X0),int(bottom+Y0)]}


def tile(background,curves,labels):
    box=(251,143,391,201)
    x0,y0,x1,y1=box
    scale=1.75
    img=Image.fromarray(background[y0:y1,x0:x1]).resize(
        (round((x1-x0)*scale),round((y1-y0)*scale)),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(img)
    for k in BANDS:
        y=round((k-y0)*scale)
        d.line((0,y,img.width-1,y),fill="#ffffff",width=1)
    for curve,color in zip(curves,COLORS,strict=True):
        for (x1,y1),(x2,y2) in zip(curve,np.roll(curve,-1,axis=0),strict=True):
            if min(y1,y2)>Y0:
                d.line(((x1-x0)*scale,(y1-y0)*scale,(x2-x0)*scale,(y2-y0)*scale),
                       fill=color,width=2)
    for item,color in zip(labels,COLORS,strict=True):
        x,y=item["chin_xy"]
        x,y=(x-x0)*scale,(y-y0)*scale
        d.ellipse((x-3,y-3,x+3,y+3),fill=color)
    return img


def main(work):
    faces=[frames(work,"neck",v,7) for v in (13,14)]
    swaps=[frames(work,"handoffs",v,16) for v in (13,14)]
    sweep=[frames(work,"neighborhood",v,72) for v in (13,14)]
    fonts=previous.fonts()
    page=Image.new("RGB",(1340,477),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((12,7),"瀬尾凪  v13／v14　頬から顎先までの輪郭",font=fonts[27],fill="#19263b")
    d.text((13,49),"橙 v13",font=fonts[18],fill=COLORS[0])
    d.text((108,49),"青 v14",font=fonts[18],fill=COLORS[1])
    d.text((207,49),"点は顎先の目安。線は見えている明るい肌の縁。",font=fonts[18],fill="#19263b")
    fixed={}
    for i,a in enumerate(ANGLES):
        x=15+i*264
        reference=faces[0][i]
        pairs=[contour(rows[i]) for rows in faces]
        values=[item[1] for item in pairs]
        fixed[str(a)]={f"v{k}":v for k,v in zip((13,14),values,strict=True)}
        d.text((x+4,87),f"{a:+g}°",font=fonts[18],fill="#19263b")
        page.paste(tile(reference,[item[0] for item in pairs],values),(x,119))
        a13,a14=values
        d.text((x+4,224),f"顎先 v13 {a13['chin_xy'][0]:g}, {a13['chin_xy'][1]}",
               font=fonts[15],fill=COLORS[0])
        d.text((x+4,246),f"顎先 v14 {a14['chin_xy'][0]:g}, {a14['chin_xy'][1]}",
               font=fonts[15],fill=COLORS[1])

    d.text((12,291),"旧切り替え角の直前と直後（±0.025°）",font=fonts[22],fill="#19263b")
    cuts={}
    index=0
    for a,pos in CUTS.items():
        per_angle={}
        for v,swap,neighbor in zip((13,14),swaps,sweep,strict=True):
            x=15+index*327
            before,after=swap[pos*2:pos*2+2]
            pairs=[contour(frame) for frame in (before,after)]
            data=[item[1] for item in pairs]
            positions=np.array([contour(f)[1]["chin_xy"] for f in neighbor[pos*9:pos*9+9]])
            per_angle[f"v{v}"]={"before":data[0],"after":data[1],
                 "peak_0125_degree_chin_step_xy":np.max(np.abs(np.diff(positions,axis=0)),axis=0).tolist()}
            d.text((x+4,333),f"{a:+g}°  v{v}　橙 直前／青 直後",font=fonts[18],fill="#19263b")
            page.paste(tile(before,[item[0] for item in pairs],data),(x,366))
            index+=1
        cuts[str(a)]=per_angle
    page.save(OUT/"v13-v14-face-outline-overlay.png",optimize=True)
    info={"coordinates":"640 × 960 Cubism Core, x rightward, y downward",
          "method":"Largest connected visible facial skin region with R ≥ 224, R − B > 18, G > 145. "
                   "Chin x is median of the bottom two rows; y is the last row. "
                   "The measurement is an estimate of the visible skin edge, not a mesh vertex.",
          "same_angle":fixed,"former_handoffs":cuts}
    (OUT/"v13-v14-face-outline-measurements.json").write_text(
        json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({a:{k:v["peak_0125_degree_chin_step_xy"] for k,v in angles.items()}
                     for a,angles in cuts.items()},ensure_ascii=False))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    main(parser.parse_args().work)
