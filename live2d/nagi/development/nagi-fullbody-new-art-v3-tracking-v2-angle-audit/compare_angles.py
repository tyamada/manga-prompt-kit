"""Compare the five reference poses with the v2 model in one coordinate system."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
DEV=ROOT.parent
TRACK=DEV/"nagi-fullbody-new-art-v3-tracking-v2"
ART=DEV/"nagi-fullbody-new-art-v3-expression-art-v2"/"art"
sys.path.insert(0,str(TRACK/"source"))
import verify_tracking as v

ANGLES=(-16,-8,0,8,16)
STEMS=("minus16","minus08","zero","plus08","plus16")
# Left and right cheek at y=165, their jaw anchor at y=175, and the chin
# apex. Points were marked on the neutral-registered Core render / reference.
CONTOURS={
 -16: (((275,165),(330,165),(280,175),(326,175),(297,190)),
       ((284,165),(346,165),(292,175),(336,175),(314,190))),
 -8: (((287,165),(347,165),(296,175),(337,175),(316,189)),
      ((290,165),(351,165),(299,175),(342,175),(322,190))),
 0: (((293,165),(352,165),(302,175),(343,175),(322,189)),
     ((292,165),(352,165),(301,175),(343,175),(322,190))),
 8: (((293,165),(352,165),(303,175),(343,175),(325,189)),
     ((292,165),(353,165),(301,175),(344,175),(324,190))),
 16: (((311,165),(370,165),(318,175),(364,175),(353,190)),
      ((300,165),(361,165),(310,175),(353,175),(335,190))),
}
# Ear regions manually delimited at the hair. Skin thresholding is confined
# to these regions so that the cheek and the neck are excluded.
# Order: screen-left ear, screen-right ear. Each box is (x0,y0,x1,y1).
EARS={
 -16: (((254,127,268,157),(337,131,361,162)),
       ((262,131,273,156),(363,131,374,157))),
 -8: (((266,130,274,156),(357,131,371,160)),
      ((266,131,278,156),(365,131,374,157))),
 0: (((269,130,280,156),(365,130,375,156)),
     ((268,131,278,156),(365,131,375,157))),
 8: (((266,130,281,156),(365,130,373,155)),
     ((266,131,277,156),(366,131,375,157))),
 16: (((280,131,302,158),(376,131,387,157)),
      ((272,131,282,156),(373,131,382,157))),
}
REFERENCE=(0,141,140)
MODEL=(217,72,42)
RECT=(239,41,405,209)


def aligned_reference(stem):
    scale=(190-48)/(300-18)
    x0=322-260*scale
    y0=48-18*scale
    with Image.open(ART/f"face-x-{stem}.png") as im:
        return im.convert("RGB").transform((640,960),Image.Transform.AFFINE,
            (1/scale,0,-x0/scale,0,1/scale,-y0/scale),
            resample=Image.Resampling.BICUBIC,fillcolor=(234,237,243))


def ear_mask(im,box):
    tile=np.asarray(im.crop(box),dtype=np.int16)
    r,g,b=tile.transpose(2,0,1)
    skin=(r>128)&(r-g>14)&(g-b>3)&(r-b>21)
    mask=np.zeros((im.height,im.width),dtype=np.uint8)
    x0,y0,x1,y1=box
    mask[y0:y1,x0:x1]=skin
    return mask


def ear_metrics(mask):
    y,x=np.where(mask)
    return {"visible_px2":len(x),"width_px":int(x.max()-x.min()+1) if len(x) else 0,
            "height_px":int(y.max()-y.min()+1) if len(y) else 0}


def measurements(angle,ref,model):
    traces=CONTOURS[angle]
    masks=[[ear_mask(im,box) for box in boxes] for im,boxes in zip((ref,model),EARS[angle])]
    ears=[{side:ear_metrics(masks[i][j]) for j,side in enumerate(("screen_left","screen_right"))}
          for i in range(2)]
    measured={}
    for i,label in enumerate(("left_cheek","right_cheek","left_jaw","right_jaw","chin")):
        a,b=traces[0][i],traces[1][i]
        measured[label]={"art_xy":a,"v2_xy":b,"dx_px":b[0]-a[0],"dy_px":b[1]-a[1]}
    far="screen_left" if angle<0 else "screen_right" if angle>0 else None
    return {"angle_x":angle,"far_ear":far,"contour":measured,
            "ears":{"art":ears[0],"v2":ears[1]}},masks


def overlay(a,b,angle,masks):
    # Align by a single pose-independent transform, then blend at 50%.
    photo=Image.blend(a,b,.5)
    blend=np.array(photo,dtype=np.float32)
    for j,color in enumerate((REFERENCE,MODEL)):
        area=(masks[j][0]|masks[j][1])>0
        blend[area]=.53*blend[area]+.47*np.array(color)
    photo=Image.fromarray(blend.astype(np.uint8))
    canvas=photo.crop(RECT).resize((332,336),Image.Resampling.BICUBIC)
    draw=ImageDraw.Draw(canvas)
    for j,color in enumerate((REFERENCE,MODEL)):
        points=CONTOURS[angle][j]
        points=[((x-RECT[0])*2,(y-RECT[1])*2) for x,y in points]
        for x,y in points[:4]:
            draw.ellipse((x-3,y-3,x+3,y+3),fill=color,outline="white")
        x,y=points[4]
        draw.line((x-5,y,x+5,y),fill=color,width=3)
        draw.line((x,y-5,x,y+5),fill=color,width=3)
    return canvas


def save_sheet(compared,out):
    b=v.BG
    label=v.LABEL
    sheet=Image.new("RGB",(1135,1885),b)
    draw=ImageDraw.Draw(sheet)
    label(draw,20,9,"瀬尾凪　顔の輪郭と耳の比較",28)
    for x,t in ((52,"原画v2"),(416,"試作v2"),(782,"50%重ね合わせ")):
        label(draw,x,47,t,19)
    for row,(angle,ref,model,masks) in enumerate(compared):
        y=79+row*354
        label(draw,1,y+11,f"{angle:+d}°",16)
        for x,im in ((50,ref),(414,model)):
            sheet.paste(im.crop(RECT).resize((332,336),Image.Resampling.LANCZOS),(x,y))
        sheet.paste(overlay(ref,model,angle,masks),(778,y))
    for x,col,t in ((58,REFERENCE,"原画の耳・輪郭点"),(315,MODEL,"試作v2の耳・輪郭点")):
        draw.ellipse((x,1860,x+11,1871),fill=col)
        label(draw,x+17,1853,t,16)
    sheet.save(out/"five-angle-overlay.png",optimize=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    work=args.work.resolve()
    controls=[v.tracking.row(ParamAngleX=angle) for angle in ANGLES]
    frames=v.tracking.render(TRACK/"runtime",controls,work,work,args.cubism,"art-alignment-audit")
    compared=[]
    report=[]
    for angle,stem,frame in zip(ANGLES,STEMS,frames,strict=True):
        ref=aligned_reference(stem)
        model=Image.fromarray(frame)
        measurement,masks=measurements(angle,ref,model)
        report.append(measurement)
        compared.append((angle,ref,model,masks))
    save_sheet(compared,out)
    (ROOT/"measurements.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    with (ROOT/"measurements.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        writer.writerow(("angle_x","left_cheek_dx_px","right_cheek_dx_px","left_jaw_dx_px",
                         "right_jaw_dx_px","chin_dx_px","chin_dy_px","art_left_ear_area_px2",
                         "v2_left_ear_area_px2","art_right_ear_area_px2","v2_right_ear_area_px2"))
        for entry in report:
            contour=entry["contour"]
            ears=entry["ears"]
            writer.writerow([entry["angle_x"],*(val["dx_px"] for val in contour.values()),
                             contour["chin"]["dy_px"],
                             *(ears[tag][side]["visible_px2"] for side in ("screen_left","screen_right")
                               for tag in ("art","v2"))])


if __name__=="__main__":
    main()
