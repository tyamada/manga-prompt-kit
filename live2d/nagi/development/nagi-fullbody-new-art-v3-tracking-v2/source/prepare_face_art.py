"""Extract face artwork and fit a continuous head deformation from the five registered drawings."""
import argparse
import csv
import json
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image, ImageDraw

# Screen direction, ordered left to right. Landmarks in the 520 px registered originals.
# Crown, outer hair contours at two heights, temples, ears, cheeks, eyes, brow, fringe, nose, mouth, chin and neck.
LANDMARKS = {
 -16: [(246,18),(121,115),(370,115),(118,181),(376,181),(155,165),(287,165),(136,200),(319,209),
       (162,236),(278,239),(167,194),(234,195),(165,168),(237,167),(183,207),(175,230),(200,261),(207,299),(231,318),(298,317)],
 -8: [(257,18),(132,115),(367,115),(123,181),(376,181),(178,165),(311,165),(159,208),(345,209),
      (181,236),(309,241),(203,194),(283,195),(202,167),(282,167),(230,203),(236,232),(248,261),(257,300),(235,319),(290,318)],
 0: [(260,18),(137,115),(371,115),(127,181),(382,181),(187,165),(331,165),(165,208),(355,208),
     (185,236),(333,236),(217,194),(300,194),(220,166),(302,165),(244,202),(260,232),(259,259),(260,300),(231,317),(289,317)],
 8: [(253,18),(129,115),(367,115),(119,181),(381,181),(191,165),(332,165),(162,209),(353,209),
     (187,238),(332,234),(223,193),(307,193),(224,166),(300,165),(246,203),(276,232),(269,260),(268,300),(229,318),(295,318)],
 16: [(265,18),(138,115),(387,115),(124,181),(396,181),(215,167),(361,168),(198,211),(372,202),
      (222,241),(357,229),(288,194),(354,194),(280,167),(350,168),(319,208),(347,232),(331,260),(322,300),(234,318),(301,317)],
}
# The exterior, center seam, and clothing anchors prevent the turn from pulling the shoulders.
PINS = [(0,0),(640,0),(0,1024),(640,1024),(170,58),(470,58),
        (172,163),(466,163),(174,222),(467,222),(235,255),(405,255),
        (220,300),(320,315),(422,300),(120,380),(520,380)]

SIDE = {
 "R": {"open": (185,177,247,211), "closed": (186,181,248,215), "brow": (201,155,247,176),
       "iris": (207,184,232,206), "eye": [(3,9),(8,5),(15,4),(22,5),(27,8),(26,11),(22,13),(15,14),(7,12)]},
 "L": {"open": (274,176,336,210), "closed": (276,180,338,214), "brow": (277,155,323,176),
       "iris": (289,184,314,206), "eye": [(2,8),(7,5),(15,4),(22,4),(27,7),(26,11),(22,13),(14,14),(7,12)]},
}

def crop(art, name, coords):
    with Image.open(art/(name+".png")) as im:
        return np.array(im.convert("RGB").crop(coords))

def put_rgb(tile, alpha, path, width, height):
    data = np.dstack((tile, np.uint8(np.rint(np.clip(alpha, 0, 1)*255))))
    Image.fromarray(data).resize((4*width,4*height),Image.Resampling.LANCZOS).save(path)

def ink(tile):
    # Skin and white of the eye are bright. Preserve the drawn dark line,
    # including soft antialiasing, without painting a skin-colored lid over bangs.
    luminance = tile[...,0].astype(float)
    return np.clip((183-luminance)/93,0,1)

def artistic_assets(art, work):
    for side, boxes in SIDE.items():
        name = side
        tile = crop(art,"neutral",boxes["open"])
        yy,xx = np.indices(tile.shape[:2])
        r,g,b=tile.astype(int).transpose(2,0,1)
        u=(xx-30)/29
        profile=10+8*u*u+(1.7 if side=="R" else -1.7)*u
        # Keep the original upper lash, with its chromatically distinct hair above it removed.
        alpha=ink(tile)*np.clip(1.2-np.abs(yy-profile)/6.5,0,1)*(b-r<22)
        alpha[:, :2]=0
        alpha[:, -2:]=0
        put_rgb(tile,alpha,work/f"Lash{name}.png",30,15)
        tile=crop(art,"blink-both",boxes["closed"])
        alpha=ink(tile)
        alpha[:12]=0
        alpha[-7:]=0
        alpha[:, :4]=0
        alpha[:, -4:]=0
        alpha[tile[...,2].astype(int)-tile[...,0].astype(int)>24]=0
        put_rgb(tile,alpha,work/f"Blink{name}.png",30,15)
        tile=crop(art,"neutral",boxes["brow"])
        alpha=ink(tile)
        yy,xx=np.indices(alpha.shape)
        # Skin-side part of the brow traces, suppress the separate hair edge.
        if side=="L":
            alpha*= (yy>2)&(yy<16)&(xx>4)&(tile[...,2].astype(int)-tile[...,0].astype(int)<26)
        else:
            alpha*= (yy>5)&(yy<16)&(xx>9)&(xx<42)&(tile[...,2].astype(int)-tile[...,0].astype(int)<26)
        put_rgb(tile,alpha,work/f"Brow{name}.png",24,7)

        tile=crop(art,"neutral",boxes["iris"])
        iris=Image.fromarray(tile).resize((44,44),Image.Resampling.LANCZOS)
        iris=np.array(iris)
        # Complete the tiny covered crescent from the original violet ramp.
        purple=iris[...,2].astype(int)-iris[...,0].astype(int)>16
        fallback=np.broadcast_to(np.array([48,42,69]), iris.shape)
        yy,xx=np.indices(iris.shape[:2])
        highlight=(iris[...,0]>182)&(np.hypot(xx-21.5,yy-21.5)<14)
        iris=np.where((purple|highlight)[...,None],iris,fallback).astype(np.uint8)
        alpha=np.clip(22-np.hypot(xx-21.5,yy-21.5),0,1)
        put_rgb(iris,alpha,work/f"Iris{name}.png",12,12)

        mask=Image.new("RGBA",(120,60))
        ImageDraw.Draw(mask).polygon([(4*x,4*y) for x,y in boxes["eye"]], fill=(247,241,244,255))
        mask.save(work/f"Sclera{name}.png")

    tile=crop(art,"mouth-000",(239,251,281,266))
    alpha=np.clip((231-tile[...,0].astype(float))/75,0,1)
    put_rgb(tile,alpha,work/"Lip.png",20,6)
    tile=crop(art,"mouth-100",(237,244,284,277))
    # Isolate the actual upper lip, oral cavity, lower lip and tongue color.
    r,g,b=tile.astype(int).transpose(2,0,1)
    # Constrain segmentation to the traced mouth contour. The lower
    # highlight and tongue are lighter than the upper lip.
    silhouette=Image.new("L",(tile.shape[1],tile.shape[0]))
    ImageDraw.Draw(silhouette).polygon([(7,12),(9,8),(14,5),(31,5),(36,8),(40,12),
                                      (39,17),(37,21),(33,25),(27,28),(20,28),
                                      (14,25),(9,21),(7,17)],fill=255)
    hull=np.array(silhouette,dtype=float)/255
    matte=np.maximum(np.clip((218-r)/86,0,1),np.clip((r-g-42)/32,0,1))
    alpha=np.minimum(hull,np.maximum(matte,.87*cv2.erode(hull,np.ones((3,3),np.uint8))))
    put_rgb(tile,alpha,work/"Mouth.png",22,14)

    widths=[]
    aperture=[]
    for key in ("018","042","070","100"):
        tile=crop(art,"mouth-"+key,(232,243,290,279))
        r,g,b=tile.astype(int).transpose(2,0,1)
        yy,xx=np.indices(r.shape)
        ys,xs=np.where((r<193)&(g<141)&(np.abs(xx-28)<22)&(yy<30))
        widths.append(int(xs.max()-xs.min()+1))
        aperture.append([int(ys.min()+243),int(ys.max()+243)])
    return {"mouth_width_pixels":widths,"mouth_upper_lower_pixels":aperture}


def basis(r2):
    return r2*np.log(np.maximum(r2,1e-10))


def field(art, work):
    # Convert the source sheet scale to the standing canvas scale used by the body cels.
    metric=np.array([.49,.54])
    image_origin=np.array([320.,51.])
    source=(np.array(LANDMARKS[0])-np.array([260.,18.]))*metric+image_origin
    points=np.vstack([source,np.array(PINS)]) / 200
    delta=points[:,None,:]-points[None,:,:]
    kernel=basis(np.sum(delta**2,axis=2))
    basis_terms=np.column_stack((np.ones(len(points)),points))
    equations=np.block([[kernel+np.eye(len(points))*.002,basis_terms],[basis_terms.T,np.zeros((3,3))]])
    angles=np.array(sorted(LANDMARKS))
    samples=np.array([LANDMARKS[a] for a in angles],float)
    slopes=np.diff(samples,axis=0)/8
    tangent=np.zeros_like(samples)
    tangent[0]=slopes[0]
    tangent[-1]=slopes[-1]
    shared=slopes[:-1]*slopes[1:]>0
    tangent[1:-1]=np.divide(2*slopes[:-1]*slopes[1:],slopes[:-1]+slopes[1:],
                           out=np.zeros_like(slopes[:-1]),where=shared)
    with (work/"head-warp.csv").open("w",encoding="ascii",newline="") as out:
        writer=csv.writer(out)
        for angle in [-30,*range(-16,17,2),30]:
            i=int(np.clip(np.searchsorted(angles,angle,side="right")-1,0,3))
            u=float(np.clip((angle-angles[i])/8,0,1))
            estimate=(2*u**3-3*u**2+1)*samples[i]+(u**3-2*u**2+u)*8*tangent[i]+(-2*u**3+3*u**2)*samples[i+1]+(u**3-u**2)*8*tangent[i+1]
            displacement=(estimate-samples[2])*metric*.84
            targets=np.vstack([displacement,np.zeros((len(PINS)+3,2))])
            weights=np.linalg.solve(equations,targets)
            writer.writerow([angle,*weights.flatten()])
    np.savetxt(work/"head-landmarks.csv",points,fmt="%.8f",delimiter=",")
    return {str(k):v for k,v in LANDMARKS.items()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("art","v1_work","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    args.work.mkdir(exist_ok=True,parents=True)
    for glob in ("Body*.png","Fringe*.png","*.motion3.json","manifest.json","placements.csv","sprites.csv","RenderComparison*.class"):
        for file in args.v1_work.glob(glob):
            shutil.copyfile(file,args.work/file.name)
    summary={"angle_landmarks":field(args.art,args.work),**artistic_assets(args.art,args.work)}
    (args.work/"source-measurements.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
