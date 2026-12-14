"""Prepare the contour and ear correction from the registered v2 artwork and audit."""
import argparse
import csv
import json
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
ART=DEV/"nagi-fullbody-new-art-v3-expression-art-v2"/"art"
AUDIT=DEV/"nagi-fullbody-new-art-v3-tracking-v2-angle-audit"/"measurements.json"
NAMES=("minus16","minus08","zero","plus08","plus16")
ANGLES=(-16,-8,0,8,16)
# The Core camera scales 640x1024 to fit 640x960.
VIEW=.9375
MARGIN=20
# Targets measured against the same neutral registration as the cheek audit.
# Screen-left eye, screen-right eye, nasal bridge, central fringe tip and lips.
UPPER={
 -16: [(280,141),(311,141),(279,158),(285,153),(289,170)],
 -8: [(294,141),(332,141),(311,158),(307,151),(314,172)],
 0: [(302,141),(344,141),(322,158),(313,152),(324,170)],
 8: [(304,141),(347,141),(331,158),(318,152),(329,172)],
 16: [(331,141),(360,141),(363,158),(350,153),(350,171)],
}
FIXED=[(145,60),(495,60),(170,130),(475,130),(178,207),(465,207),
       (215,251),(268,239),(322,239),(372,239),(420,251),(220,331),(410,331),
       (238,46),(318,45),(403,46)]
# Earlobe and outside rim, from the visible region of each source drawing.
# Each tuple gives the rendered x/y and visible dimensions.
EAR_KEYS={
 -16: ((272,142,1.0,14,.0),(349,145,23,31,1)),
 -8: ((269.5,143,2.9,18,1),(364,145,12,24,1)),
 0: ((274,142,5.8,23,1),(370,142,5.7,23,1)),
 8: ((273,143,10,23,1),(369,143,3.2,17,1)),
 16: ((291,145,20,28,1),(374,143,1.0,14,.0)),
}

def screen_to_canvas(xy):
    return (np.asarray(xy)-[MARGIN,0])/VIEW


def kernel(r2):
    return r2*np.log(np.maximum(r2,1e-10))


def export_warp(work):
    audit=json.loads(AUDIT.read_text(encoding="utf-8"))
    neutral=audit[2]["contour"]
    source=np.array([*[entry["v2_xy"] for entry in neutral.values()],*UPPER[0],*FIXED],dtype=float)
    points=screen_to_canvas(source)/200
    deltas=points[:,None,:]-points[None,:,:]
    ext=np.column_stack((np.ones(len(points)),points))
    system=np.block([[kernel(np.sum(deltas*deltas,axis=2))+np.eye(len(points))*.00045,ext],
                     [ext.T,np.zeros((3,3))]])
    stencil=[]
    for entry in audit:
        angle=entry["angle_x"]
        trace=np.array([point["art_xy"] for point in entry["contour"].values()],dtype=float)
        # Keep the v2 neutral face registration exactly. Fit turn deltas to the art.
        registration=source[:5]-np.array([point["art_xy"] for point in neutral.values()])
        target=np.vstack([trace+registration,np.array(UPPER[angle]),np.array(FIXED)])
        stencil.append(target-source)
    stencil=np.array(stencil)
    slopes=np.diff(stencil,axis=0)/8
    tangent=np.zeros_like(stencil)
    tangent[0]=slopes[0]
    tangent[-1]=slopes[-1]
    valid=slopes[:-1]*slopes[1:]>0
    tangent[1:-1]=np.divide(2*slopes[:-1]*slopes[1:],slopes[:-1]+slopes[1:],
                            out=np.zeros_like(slopes[:-1]),where=valid)
    with (work/"head-warp.csv").open("w",encoding="ascii",newline="") as out:
        writer=csv.writer(out)
        for angle in (-30,*range(-16,17,2),30):
            i=int(np.clip(np.searchsorted(ANGLES,angle,side="right")-1,0,3))
            u=float(np.clip((angle-ANGLES[i])/8,0,1))
            displacement=((2*u**3-3*u**2+1)*stencil[i]+(u**3-2*u**2+u)*8*tangent[i]
                          +(-2*u**3+3*u**2)*stencil[i+1]+(u**3-u**2)*8*tangent[i+1])
            weights=np.linalg.solve(system,np.vstack((displacement/VIEW,np.zeros((3,2)))))
            writer.writerow([angle,*weights.flatten()])
    np.savetxt(work/"head-landmarks.csv",points,fmt="%.8f",delimiter=",")


def reference_view(stem):
    scale=(190-48)/(300-18)
    x=322-260*scale
    y=48-18*scale
    with Image.open(ART/f"face-x-{stem}.png") as art:
        return art.convert("RGB").transform((640,960),Image.Transform.AFFINE,
                 (1/scale,0,-x/scale,0,1/scale,-y/scale),resample=Image.Resampling.BICUBIC)


def skin(rgb):
    r,g,b=rgb.astype(np.int16).transpose(2,0,1)
    return (r>128)&(r-g>14)&(g-b>3)&(r-b>21)


def polygon_mask(shape,polygon):
    matte=np.zeros(shape,np.uint8)
    cv2.fillPoly(matte,[np.asarray(polygon,dtype=np.int32)],255)
    return matte


def make_ear_art(work):
    Image.new("RGBA",(96,116),(45,40,65,255)).save(work/"EarOpening.png")
    for index,(stem,box,outline) in enumerate((
       ("plus16",(280,130,304,160),[(6,2),(12,1),(18,5),(20,11),(20,16),(22,23),
                                  (21,27),(14,26),(9,23),(4,17),(2,13),(3,7)]),
       ("minus16",(335,130,362,163),[(17,2),(22,2),(25,6),(26,12),(24,20),(18,25),
                                    (12,29),(3,31),(1,27),(4,21),(6,17),(5,13),
                                    (8,9),(12,7),(13,4)]),
    )):
        tile=np.array(reference_view(stem).crop(box))
        matte=polygon_mask(tile.shape[:2],outline)
        matte=cv2.GaussianBlur(matte,(3,3),.47)
        # Fill translucent boundary RGB from the ear interior, instead of carrying
        # a dark outline from the source hair into the narrow far-ear states.
        rgb=tile.copy()
        bg=(~skin(tile))&(matte>0)
        rgb=cv2.inpaint(rgb,np.uint8(bg)*255,2,cv2.INPAINT_TELEA)
        img=Image.fromarray(np.dstack((rgb,matte))).resize((96,116),Image.Resampling.LANCZOS)
        img.save(work/("EarR.png" if index==0 else "EarL.png"))
    with (work/"ear-keys.csv").open("w",encoding="ascii",newline="") as out:
        writer=csv.writer(out)
        for angle in (-30,*ANGLES,30):
            ears=EAR_KEYS[int(np.clip(angle,-16,16))]
            result=[angle]
            for x,y,width,height,opacity in ears:
                result.extend([(x-MARGIN)/VIEW,y/VIEW,width/VIEW,height/VIEW,opacity])
            writer.writerow(result)


def restore_hair(built,work):
    coords=np.loadtxt(built/"placements.csv",delimiter=",")
    tally=[]
    ear_offset=np.array([[-28.5,2.5],[30.,2.5]])
    for row in csv.reader((built/"sprites.csv").read_text(encoding="ascii").splitlines()):
        name,x,y,_,*ids=row
        if not name.startswith("Body") or int(y)>120:
            continue
        x,y=int(x),int(y)
        with Image.open(built/(name+".png")) as im:
            tile=np.array(im.convert("RGBA"))
        a=np.zeros(tile.shape[:2],np.uint8)
        points=coords[int(ids[0]),:4].reshape(2,2)+ear_offset
        for index,(ex,ey) in enumerate(points):
            cx,cy=int(round(ex-x)),int(round(ey-y))
            x0,x1=max(0,cx-12),min(tile.shape[1],cx+13)
            y0,y1=max(0,cy-16),min(tile.shape[0],cy+20)
            if x1<=x0 or y1<=y0:
                continue
            patch=tile[y0:y1,x0:x1]
            complexion=skin(patch[:,:,:3])&(patch[...,3]>160)
            count, labels, stats, centers=cv2.connectedComponentsWithStats(np.uint8(complexion))
            chosen=np.zeros_like(complexion)
            for n in range(1,count):
                sx,sy,cw,ch,area=stats[n]
                px,py=centers[n]+[x0,y0]
                inner_edge=(sx+cw>=x1-x0-1) if index==0 else (sx<=1)
                if (not inner_edge and 5<=area<=235 and abs(px-cx)<9 and abs(py-cy)<13):
                    chosen|=labels==n
            a[y0:y1,x0:x1]|=np.uint8(chosen)*255
        if a.any():
            a=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
            pix=tile[:,:,:3].copy()
            # Replicate the neighboring hair texture in the space left by the baked ears.
            changed=cv2.inpaint(pix,a,4,cv2.INPAINT_TELEA)
            tile[:,:,:3]=np.where(a[...,None]>0,changed,pix)
            Image.fromarray(tile).save(work/(name+".png"),compress_level=4)
            tally.append(name)
    (work/"restored-hair.json").write_text(json.dumps(tally)+"\n",encoding="ascii")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v2_work",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    base,dest=args.v2_work,args.work
    dest.mkdir(exist_ok=True,parents=True)
    for pattern in ("Body*.png","Fringe*.png","Lash*.png","Sclera*.png","Blink*.png","Iris*.png",
                    "Brow*.png","Lip.png","Mouth.png","*.motion3.json","manifest.json",
                    "placements.csv","sprites.csv","RenderComparison*.class","source-measurements.json"):
        for file in base.glob(pattern):
            shutil.copyfile(file,dest/file.name)
    export_warp(dest)
    make_ear_art(dest)
    with (dest/"feature-turn.csv").open("w",encoding="ascii",newline="") as out:
        writer=csv.writer(out)
        neutral=np.array(UPPER[0],dtype=float)
        for angle in (-30,*ANGLES,30):
            current=np.array(UPPER[int(np.clip(angle,-16,16))],dtype=float)
            delta=(current-neutral)/VIEW
            # Eye, eye, brow, brow, mouth. Small vertical brow offsets
            # track the curve of the eyebrow around the turning forehead.
            ordered=np.vstack((delta[:2],delta[:2]+[0,-.3*abs(angle)/16],delta[4:5]))
            writer.writerow([angle,*ordered.flatten()])
    restore_hair(base,dest)


if __name__=="__main__":
    main()
