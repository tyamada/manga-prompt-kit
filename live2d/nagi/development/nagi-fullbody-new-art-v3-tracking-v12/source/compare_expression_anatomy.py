"""Compare the 20 v12 expression states to their registered drawing plates."""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image,ImageDraw

from verify_v12 import ANGLES, BOX, CAPTIONS, CREDIT, BG, OUT, ROOT, art_plate, label, presets, tracking
from compare_face_and_uniform import SHOULDERS, neck_at_y200, ribbon_bounds
from compare_expression_originals import tile

FACE_CENTERS=(293,314,323,328,353)
TORSO=(215,187,433,269)
BACKGROUND=(244,245,248)
# The lower measurement uses the top-arm/clothing silhouette, not a joint.
ART_SLEEVE_HINTS=((224,416),(224,415),(225,417),(220,415),(223,416))
# Points read on the annotated 640 x 960 grid in the common crop.
COLLAR_V12=((324,228),(322,229),(323,228),(322,229),(325,228))


def source_frame(i,j):
    page=Image.new("RGB",(640,960),BACKGROUND)
    page.paste(art_plate(i,j),BOX[:2])
    return page


def iris_colors(image,point):
    x,y=map(round,point)
    r,g,b=np.asarray(image)[y-8:y+9,x-10:x+11].astype(int).transpose(2,0,1)
    mask=(b>105)&(r<184)&(b-r>23)&(b-g>23)
    yy,xx=np.where(mask)
    if not len(xx):
        return {"pixels":0,"center_xy":None}
    return {"pixels":len(xx),"center_xy":[round(float(xx.mean()+x-10),2),
                                          round(float(yy.mean()+y-8),2)]}


def center_delta(a,b):
    if a["center_xy"] is None or b["center_xy"] is None:
        return None
    return [round(v-u,2) for u,v in zip(a["center_xy"],b["center_xy"],strict=True)]


def open_ink(image,point):
    # Measure the main mouth-color component, excluding shade from other parts.
    x,y=map(round,point)
    r,g,b=np.asarray(image)[y-5:y+10,x-10:x+11].astype(int).transpose(2,0,1)
    mask=(r<212)&(g<151)&(b<161)&(r-g>=20)
    count,labels,stats,_=cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    if count<2:
        return {"pixels":0,"center_xy":None}
    winner=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))
    yy,xx=np.where(labels==winner)
    return {"pixels":len(xx),"width_px":int(np.ptp(xx)+1),"height_px":int(np.ptp(yy)+1),
            "center_xy":[round(float(xx.mean()+x-10),2),round(float(yy.mean()+y-5),2)]}


def edge_width(image,y,side_hints=None):
    rgb=np.asarray(image)[y].astype(int)
    if side_hints:
        gradient=np.max(np.abs(rgb[2:]-rgb[:-2]),axis=1)
        l,r=side_hints
        spans=(range(l-5,l+6),range(r-5,r+6))
        edges=tuple(int(max(span,key=lambda x:gradient[x-1])) for span in spans)
    else:
        apparent=np.max(np.abs(rgb-np.array(BACKGROUND)),axis=1)>24
        left=np.flatnonzero(apparent[211:257])
        right=np.flatnonzero(apparent[381:435])
        if not len(left) or not len(right):
            raise RuntimeError(f"An upper-body edge is outside the viewport at y={y}")
        edges=(int(left[0]+211),int(right[-1]+381))
    return {"outer_x":edges,"width_px":edges[1]-edges[0]}


def center_neck(image):
    left,right=neck_at_y200(image)
    return {"left_x":left,"right_x":right,"width_px":right-left+1,"center_x":(left+right)/2}


def compare_states(original,model,registration):
    result=[]
    for j,caption in enumerate(CAPTIONS):
        for i,angle in enumerate(ANGLES):
            at=j*5+i
            points=registration[i]["registered_landmarks"]
            source,render=original[at],model[at]
            eye_values=[]
            for p in points[:2]:
                a,b=iris_colors(source,p),iris_colors(render,p)
                eye_values.append({"art":a,"v12":b,"center_delta_xy":center_delta(a,b)})
            data={"angle_x":angle,"expression":caption,"eye_screen_left":eye_values[0],
                  "eye_screen_right":eye_values[1]}
            if j==2:
                a,b=open_ink(source,points[3]),open_ink(render,points[3])
                data["open_mouth_color"]={"art":a,"v12":b,"center_delta_xy":center_delta(a,b)}
            result.append(data)
    return result


def compare_torso(original,model,registration):
    result=[]
    for i,angle in enumerate(ANGLES):
        a,b=original[i],model[i]
        records={}
        for y,hints in ((235,SHOULDERS[angle][0]),(250,ART_SLEEVE_HINTS[i])):
            # Restrict edge detection to the outline neighborhood to exclude folds.
            dx=round(registration[i]["knot_shift_xy"][0])
            records[str(y)]={"art":edge_width(a,y,tuple(x+dx for x in hints)),
                             "v12":edge_width(b,y)}
        c=registration[i]["registered_landmarks"][4]
        point=[round(x) for x in c]
        # Compare identical pixels across expressions below the chin.
        stability={}
        for label_name,set_ in (("art",original),("v12",model)):
            ref=np.asarray(set_[i])[193:269,215:433]
            stability[label_name]=[
                int(np.any(ref!=np.asarray(set_[j*5+i])[193:269,215:433],axis=2).sum())
                for j in range(1,4)]
        result.append({"angle_x":angle,
            "neck_y200":{"art":center_neck(a),"v12":center_neck(b)},
            "collar_v":{"art":point,"v12":COLLAR_V12[i],
                        "delta_xy_px":[COLLAR_V12[i][k]-point[k] for k in range(2)]},
            "shoulders_upper_torso_scanlines":records,
            "visible_ribbon":{"art":ribbon_bounds(a),"v12":ribbon_bounds(b)},
            "torso_changed_pixels_vs_neutral":stability})
    return result


def face_sheet(art,model):
    page=Image.new("RGB",(1785,823),BG)
    draw=ImageDraw.Draw(page)
    label(draw,13,8,"瀬尾凪　4表情・5方向の目・鼻・口",28)
    label(draw,13,48,"各方向の左は登録済み作画資料、右は試作v12。同じ領域を同じ倍率で拡大。",17)
    for i,angle in enumerate(ANGLES):
        label(draw,147+i*354,76,f"{angle:+d}°",17)
    for j,caption in enumerate(CAPTIONS):
        y=108+j*170
        label(draw,14,y,caption,18)
        for i in range(5):
            x=14+i*354
            face=(FACE_CENTERS[i]-42,120,FACE_CENTERS[i]+42,185)
            for k,im in enumerate((art[j*5+i],model[j*5+i])):
                page.paste(tile(im,face,167),(x+k*171,y+31))
    label(draw,15,797,CREDIT,14)
    page.save(OUT/"v12-expression-face-details.png",optimize=True)


def torso_sheet(art,model):
    page=Image.new("RGB",(1395,501),BG)
    draw=ImageDraw.Draw(page)
    label(draw,14,9,"瀬尾凪　首・襟・肩・胸元の5方向比較",27)
    label(draw,14,44,"作画資料とv12の両方に写る範囲。4表情で衣装の形が同じため、通常顔で表示。",17)
    for y,caption in ((93,"原画"),(217,"試作v12"),(341,"重ね合わせ")):
        label(draw,13,y+5,caption,15)
    for i,angle in enumerate(ANGLES):
        x=111+i*255
        label(draw,x+94,70,f"{angle:+d}°",18)
        overlay=Image.blend(art[i],model[i],.5)
        for y,im in ((93,art[i]),(217,model[i]),(341,overlay)):
            page.paste(tile(im,TORSO,245),(x,y))
    label(draw,15,470,CREDIT,14)
    page.save(OUT/"v12-neck-collar-shoulders-comparison.png",optimize=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=ROOT/"runtime"
    registration=tracking.read(ROOT/"art/registration.json")["directions"]
    parameters=[tracking.row(ParamAngleX=x,**controls)
                for controls in presets(runtime) for x in ANGLES]
    frames=tracking.render(runtime,parameters,work,work,args.cubism,"v12-anatomy-comparison")
    art=[source_frame(i,j) for j in range(4) for i in range(5)]
    model=[Image.fromarray(f) for f in frames]
    face_sheet(art,model)
    torso_sheet(art,model)
    tracking.dump(OUT/"v12-art-anatomy-measurements.json",{
        "camera_canvas_px":[640,960],
        "torso_common_crop_xyxy":list(TORSO),
        "notes":{
            "eyes":"Centroid and area of detected violet pixels near each registered iris, not the physical iris size.",
            "mouth":"Largest contiguous mouth-ink region in the surprise preset; visual comparison used for faint closed lips.",
            "torso":"Neck at y200, garment edges at y235 and y250. Collar V read visually, ribbon measured in common visible crop.",
            "references":"Registered directional drawings, with composited facial expression art for the three non-neutral presets."
        },
        "face":compare_states(art,model,registration),
        "torso":compare_torso(art,model,registration),
    })


if __name__=="__main__":
    main()
