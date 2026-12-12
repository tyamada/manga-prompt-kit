"""Compare v12 hair against the five registered original-art views."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from verify_v12 import ANGLES, CAPTIONS, CREDIT, BG, OUT, ROOT, label, presets, tracking
from compare_expression_anatomy import source_frame
from compare_expression_originals import tile

HEAD=(217,43,426,263)
# Y is in the original 640 x 960 verification raster, not in the enlarged sheet.
ROWS=(65,80,115,150,178,205,220)
CENTERS=(293,314,323,328,353)
ART_COLOR=(0,155,149)
MODEL_COLOR=(231,80,45)


def hair_span(image):
    x0,y0,x1,y1=HEAD
    r,g,b=np.asarray(image)[y0:y1,x0:x1].astype(np.int16).transpose(2,0,1)
    dark=(r<131)&(b<173)&(b-r>=7)&(b-g>=6)
    return np.maximum.accumulate(dark,axis=1)&np.maximum.accumulate(dark[:,::-1],axis=1)[:,::-1]


def edges(span,y):
    x=np.flatnonzero(span[y-HEAD[1]])+HEAD[0]
    if len(x)==0:
        raise RuntimeError(f"No hair-colored pixels at y={y}")
    return (int(x[0]),int(x[-1]))


def outline_overlay(a,b):
    s,t=hair_span(a),hair_span(b)
    # Below the shoulders the two long front locks and the rear mass are
    # interrupted by pale clothing. Show those overlaps on the detail sheet.
    cutoff=221-HEAD[1]
    s[cutoff:]=False
    t[cutoff:]=False
    visible=np.asarray(Image.blend(a.crop(HEAD),b.crop(HEAD),.5),dtype=np.float32).copy()
    for area,color in ((s&~t,ART_COLOR),(t&~s,MODEL_COLOR)):
        visible[area]=visible[area]*.33+np.asarray(color)*.67
    out=Image.fromarray(np.uint8(np.rint(visible)))
    return out.resize((236,248),Image.Resampling.LANCZOS)


def overview(art,model):
    page=Image.new("RGB",(1376,925),BG)
    draw=ImageDraw.Draw(page)
    label(draw,14,9,"瀬尾凪　原画v2と試作v12の髪の外周",28)
    label(draw,14,46,"襟とリボンを基準に同じ画角で比較。色を付けた範囲は肩の上まで。",17)
    for y,caption in ((98,"原画"),(356,"試作v12"),(614,"外周差")):
        label(draw,13,y+3,caption,15)
    for i,(a,b,angle) in enumerate(zip(art,model,ANGLES,strict=True)):
        x=112+i*250
        label(draw,x+90,74,f"{angle:+d}°",18)
        for y,im in ((98,a),(356,b)):
            page.paste(tile(im,HEAD,236),(x,y))
        page.paste(outline_overlay(a,b),(x,614))
    label(draw,15,872,"青緑　原画の外縁が外に出る範囲　　朱　試作v12の外縁が外に出る範囲",16)
    label(draw,15,900,CREDIT,14)
    page.save(OUT/"v12-hair-outer-outline.png",optimize=True)


def region_sheet(art,model):
    page=Image.new("RGB",(1698,680),BG)
    draw=ImageDraw.Draw(page)
    label(draw,14,9,"瀬尾凪　前髪・顔脇の毛束・後ろ髪",28)
    label(draw,14,45,"各方向の左は原画、右は試作v12。通常顔を同じ部分・同じ倍率で表示。",17)
    for i,angle in enumerate(ANGLES):
        label(draw,137+i*337,72,f"{angle:+d}°",17)
    for y,name in ((99,"前髪　額から目元"),(277,"顔脇の毛束　こめかみから頬・耳"),(455,"後ろ髪　首から肩・胸元")):
        label(draw,14,y,name,17)
    for i,(a,b) in enumerate(zip(art,model,strict=True)):
        center=CENTERS[i]
        regions=((center-58,82,center+58,159),(center-65,124,center+65,214),(222,172,421,266))
        for j,box in enumerate(regions):
            y=124+j*178
            for k,im in enumerate((a,b)):
                page.paste(tile(im,box,163),(13+i*337+k*167,y))
    label(draw,14,652,CREDIT,14)
    page.save(OUT/"v12-bangs-side-back-hair.png",optimize=True)


def build_report(art,model):
    angles=[]
    for i,angle in enumerate(ANGLES):
        states=[]
        baseline_art=hair_span(art[i])
        baseline_model=hair_span(model[i])
        for j,caption in enumerate(CAPTIONS):
            a=hair_span(art[j*5+i])
            b=hair_span(model[j*5+i])
            lines=[]
            for y in ROWS:
                source=edges(a,y)
                live=edges(b,y)
                lines.append({"y":y,"art_x":source,"v12_x":live,
                              "v12_minus_art_x":[live[k]-source[k] for k in (0,1)]})
            states.append({"expression":caption,"scanlines":lines,
                           "outer_span_pixel_delta_vs_neutral":{
                               "art":int(np.count_nonzero(a!=baseline_art)),
                               "v12":int(np.count_nonzero(b!=baseline_model))}})
        angles.append({"angle_x":angle,"states":states})
    tracking.dump(OUT/"v12-hair-comparison.json",{
        "coordinate_canvas_px":[640,960],"crop_xyxy":list(HEAD),
        "method":"Dark purple hair color, using the first and last qualifying pixels per row. Filled spans visualize only differences at the outer silhouette. Interior strands and overlaps are assessed visually.",
        "angles":angles})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=ROOT/"runtime"
    values=[tracking.row(ParamAngleX=x,**controls)
            for controls in presets(runtime) for x in ANGLES]
    frames=tracking.render(runtime,values,work,work,args.cubism,"v12-hair-comparison")
    model=[Image.fromarray(frame) for frame in frames]
    art=[source_frame(i,j) for j in range(4) for i in range(5)]
    build_report(art,model)
    overview(art[:5],model[:5])
    region_sheet(art[:5],model[:5])


if __name__=="__main__":
    main()
