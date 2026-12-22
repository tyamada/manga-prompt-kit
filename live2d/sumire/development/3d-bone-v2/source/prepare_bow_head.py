"""Register bow head poses without crossfading eye or glasses line art."""
from pathlib import Path
import csv
import sys

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
PARTS=ROOT/"source"/"parts"
sys.path.insert(0,str(ROOT.parent/"3d-bone-v1"/"source"))
sys.dont_write_bytecode=True
from hand_transitions import field, nearest_colors, warp

BOX=(146,0,368,225)
# Paired original marks include the lens edges, bridge, brows and eyelids.
POINTS={
 "HeadFront":[(254,7),(226,18),(281,19),(182,66),(330,67),(164,133),(343,132),
    (184,171),(324,170),(209,188),(312,186),
    (229,110),(279,110),(255,113),(255,166),(255,145),(252,126),
    (208,109),(247,113),(267,113),(303,110),(229,129),(280,130),
    (227,88),(279,87),(213,142),(299,141)],
 "HeadBow":[(254,30),(226,39),(282,41),(181,78),(330,77),(167,144),(342,142),
    (190,174),(325,173),(209,194),(307,192),
    (227,176),(279,176),(255,184),(256,201),(255,194),(254,187),
    (213,180),(248,184),(267,184),(296,180),(229,194),(279,195),
    (229,165),(280,161),(216,188),(295,188)],
}
FEATURE_BOUNDARIES={
 "HeadFront":[(192,81),(222,74),(293,75),(315,88),(318,125),(302,152),
              (279,169),(254,176),(225,165),(204,151),(191,124)],
 "HeadBow":[(192,157),(225,152),(295,150),(315,162),(315,182),(301,203),
            (275,210),(256,213),(229,209),(206,200),(191,179)],
}
COLLAR_CUT={
 "HeadFront":[(218,199),(236,168),(243,166),(255,172),(267,166),
              (275,158),(294,196),(294,224),(218,224)],
 "HeadBow":[(216,189),(227,193),(241,199),(254,204),(266,201),
            (281,196),(290,189),(295,224),(213,224)],
}

def sample(name,row):
    im=Image.new("RGBA",(BOX[2]-BOX[0],BOX[3]-BOX[1]))
    im.paste(Image.open(PARTS/(name+".png")),(int(row[4])-BOX[0],int(row[5])-BOX[1]))
    data=np.asarray(im).copy()
    collar=np.zeros(data.shape[:2],np.uint8)
    cv2.fillPoly(collar,[np.array(COLLAR_CUT[name],np.int32)-np.array(BOX[:2],np.int32)],255)
    data[collar>0,3]=0
    if name=="HeadBow":
        r,g,b=data[:,:,:3].astype(np.int16).transpose(2,0,1)
        y,x=np.indices(r.shape);y+=BOX[1];x+=BOX[0]
        lower_side=(y>=168)&((x<222)|(x>292))
        # These purple border pixels are the vest underneath the hair in the bow illustration.
        jacket=lower_side&(b>=r-12)&(b-g>14)&(r-g>11)&(b>=89)
        data[jacket,3]=0
    h,w=data.shape[:2]
    anchors=np.array(POINTS[name],dtype=float)-np.array(BOX[:2])
    pins=np.array([(0,0),(w-1,0),(0,h-1),(w-1,h-1),(0,h/2),(w-1,h/2)])
    return np.vstack((anchors,pins)),nearest_colors(data),field(data[:,:,3]/255),data

def registered_drawing(a,b,t):
    h,w=a[2].shape
    gy,gx=np.mgrid[:h,:w]
    xy=np.column_stack((gx.ravel(),gy.ravel()))
    anchors=(1-t)*a[0]+t*b[0]
    col_a,shape_a=warp(a[:3],anchors,xy,(h,w))
    col_b,shape_b=warp(b[:3],anchors,xy,(h,w))
    wa=(1-t)*np.clip(shape_a+.85,.08,1)
    wb=t*np.clip(shape_b+.85,.08,1)
    ratio=wb/(wa+wb)
    fa=np.array(FEATURE_BOUNDARIES["HeadFront"])
    fb=np.array(FEATURE_BOUNDARIES["HeadBow"])
    boundary=np.round((1-t)*fa+t*fb-np.array(BOX[:2])).astype(np.int32)
    use_face=np.zeros((h,w),np.uint8)
    cv2.fillPoly(use_face,[boundary],255)
    # Every point covering eye, bridge and both rims uses a single face.
    # Feather only outside that region, into the surrounding hair.
    spread=cv2.distanceTransform(1-(use_face>0).astype(np.uint8),cv2.DIST_L2,5)
    use_face=np.clip(1-spread/6,0,1)
    owner=1 if t>=.5 else 0
    mix=(ratio*(1-use_face)+owner*use_face)[:,:,None]
    # Use the same source silhouette at the chin to keep the collar behind it.
    shape_mix=(1-t)*shape_a+t*shape_b
    head_shape=shape_b if owner==1 else shape_a
    alpha=np.clip(shape_mix*(1-use_face)+head_shape*use_face+.5,0,1)
    rgb=col_a*(1-mix)+col_b*mix
    rgba=np.concatenate((rgb,255*alpha[:,:,None]),axis=2).round().clip(0,255).astype(np.uint8)
    return Image.fromarray(rgba)

def generate():
    with (PARTS/"layers.csv").open() as f:
        rows=[r for r in csv.reader(f) if not r[0].startswith("HeadMid")]
    lookup={r[0]:r for r in rows}
    a,b=(sample(name,lookup[name]) for name in ("HeadFront","HeadBow"))
    poses=[(.22,"HeadFront")]
    n=10
    for i in range(1,n):
        t=i/n
        image=registered_drawing(a,b,t)
        name=f"HeadMid{i:02}"
        box=image.getchannel("A").getbbox()
        image.crop(box).save(PARTS/(name+".png"))
        coords=tuple(x+o for x,o in zip(box,(*BOX[:2],*BOX[:2])))
        rows.append([name,"Head",350,"pose",*coords])
        poses.append((.22+.60*t,name))
    # Save the cleaned bow drawing at the same registered coordinates.
    bow=Image.fromarray(b[3])
    box=bow.getchannel("A").getbbox()
    bow.crop(box).save(PARTS/"HeadBow.png")
    lookup["HeadBow"][4:]=[x+o for x,o in zip(box,(*BOX[:2],*BOX[:2]))]
    poses.append((.82,"HeadBow"))
    for row in rows:
        if row[0] in {"HeadFront","HeadBow"}:
            row[1]="Head";row[3]="pose";row[2]="350"
    with (PARTS/"layers.csv").open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
    with (PARTS/"bow-head-visibility.csv").open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        for i,(center,name) in enumerate(poses):
            lo=(poses[i-1][0]+center)/2 if i else 0
            hi=(poses[i+1][0]+center)/2 if i+1<len(poses) else 1
            writer.writerow((name,f"{lo:.5f}",f"{hi:.5f}"))

if __name__=="__main__":
    generate()
