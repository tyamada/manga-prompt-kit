"""Register the new F025 art and fit Explain hand, cuff, and hair cels locally."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v156/source"))
from prepare_v156 import SCALE, copy_inputs, ease, write_json

NEW_ART=DEV/"nagi-fullbody-new-art-v3-tracking-v156/motion-art/explain-0833.png"
IDLE=DEV/"nagi-fullbody-new-art-v3/art/idle.png"
# The art around F025 follows the existing hand trajectory on adjacent exposures.
# Values are reference weight, horizontal offset, and vertical offset in render pixels.
POSES={90:(.12,-4.0,6.2),91:(.29,-2.8,4.0),92:(.59,-1.0,1.6),93:(.94,0.,0.),
       94:(.71,.6,-.7),95:(.48,-.9,-1.5),96:(.27,-1.7,-2.3),97:(.11,-2.9,-3.)}


def shoe_anchors(image):
    alpha=np.asarray(image)[...,3]>=128
    ys,xs=np.where(alpha)
    bottom=int(ys.max())
    pairs=[]
    axis=float(np.median(xs[(ys>=bottom-30)]))
    for side in (xs<axis,xs>=axis):
        local_bottom=int(ys[side].max())
        sole=xs[side&(ys>=local_bottom-6)]
        pairs.append([round(float(np.median(sole)),2),local_bottom])
    return int(ys.min()),bottom,pairs


def register(art_path,idle_path):
    idle=Image.new("RGBA",(640,960))
    with Image.open(idle_path) as image:
        idle.paste(image.convert("RGBA").resize((600,960),Image.Resampling.LANCZOS),(20,0))
    with Image.open(art_path) as image:
        new=image.convert("RGBA")
    top,bottom,feet=shoe_anchors(new)
    idle_top,idle_bottom,idle_feet=shoe_anchors(idle)
    scale=(idle_bottom-idle_top)/(bottom-top)
    dx=float(np.mean(idle_feet,axis=0)[0]-np.mean(feet,axis=0)[0]*scale)
    dy=idle_top-top*scale
    fitted=new.transform(idle.size,Image.Transform.AFFINE,(1/scale,0,-dx/scale,0,1/scale,-dy/scale),
                         Image.Resampling.BICUBIC)
    fit_top,fit_bottom,fit_feet=shoe_anchors(fitted)
    return fitted,idle,{"canvas_px":list(idle.size),"scale":scale,"translation_px":[dx,dy],
                        "idle":{"crown_y":idle_top,"sole_y":idle_bottom,"feet_xy":idle_feet},
                        "registered":{"crown_y":fit_top,"sole_y":fit_bottom,"feet_xy":fit_feet}}


def premultiply(pixels):
    rgba=pixels.astype(np.float32)/255
    rgba[...,:3]*=rgba[...,3:4]
    return rgba


def gray(premult):
    return np.uint8(np.clip(cv2.cvtColor(premult[...,:3]+.956*(1-premult[...,3:4]),cv2.COLOR_RGB2GRAY)*255,0,255))


def flow(from_image,to_image,cap):
    vectors=cv2.calcOpticalFlowFarneback(gray(from_image),gray(to_image),None,.5,3,19,4,5,1.15,0)
    return vectors*np.minimum(1,cap/np.maximum(np.linalg.norm(vectors,axis=2),1e-5))[...,None]


def fit_cel(cel,ref,left,top,pose):
    strength,dx,dy=POSES[pose]
    # Limit the operation to the explaining arm and the locks behind its elbow.
    l=max(0,int((148-20)/SCALE)-left)
    t=max(0,int(291/SCALE)-top)
    r=min(cel.shape[1],int(np.ceil((276-20)/SCALE))-left)
    b=min(cel.shape[0],int(np.ceil(440/SCALE))-top)
    source=premultiply(cel[t:b,l:r])
    yy,xx=np.indices(source.shape[:2],dtype=np.float32)
    x=(xx+l+left)*SCALE+20
    y=(yy+t+top)*SCALE
    target=cv2.remap(ref,x-dx,y-dy,cv2.INTER_LINEAR)
    arm=ease((x-149)/8)*ease((254-x)/14)*ease((y-292)/12)*ease((370-y)/9)
    hair=ease((x-197)/12)*ease((273-x)/13)*ease((y-351)/12)*ease((437-y)/14)
    # Protect blouse at the upper edge of the hair patch.
    alpha=source[...,3]
    red=source[...,0]/np.maximum(alpha,1e-5)
    hair*=1-ease((red-.42)/.20)*ease((alpha-.55)/.35)*(1-ease((y-366)/13))
    amount=strength*np.maximum(arm,hair*.94)
    # Morph both surfaces toward the shared position before combining them.
    forward=flow(source,target,13/SCALE)
    backward=flow(target,source,13/SCALE)
    moved=cv2.remap(source,xx-forward[...,0]*amount,yy-forward[...,1]*amount,cv2.INTER_LINEAR)
    guide=cv2.remap(target,xx-backward[...,0]*(1-amount),yy-backward[...,1]*(1-amount),cv2.INTER_LINEAR)
    blended=moved*(1-amount[...,None])+guide*amount[...,None]
    # Prefer one contour when a hair edge or fingertip exists in only one image.
    # The alpha curve returns to an ordinary blend at the ends of the transition.
    softness=.50+.16*np.sin(np.pi*amount)
    a=np.clip((blended[...,3]-(1-softness))/np.maximum(2*softness-1,.04),0,1)
    emph=ease((amount-.18)/.5)*.66
    alpha=blended[...,3]+(a-blended[...,3])*emph
    color=blended[...,:3]/np.maximum(blended[...,3:4],1e-6)
    result=cel.copy()
    patch=np.uint8(np.rint(np.clip(np.dstack((color,alpha)),0,1)*255))
    result[t:b,l:r]=np.where((amount>0)[...,None],patch,cel[t:b,l:r])
    return result


def main(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    art,idle,registration=register(NEW_ART,IDLE)
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    art.save(preview/"explain-0833-registered.png",optimize=True)
    write_json(preview/"registration.json",registration)
    ref=premultiply(np.asarray(art))
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        rows={row[0]:row for row in csv.reader(stream)}
    edits=[]
    for pose,spec in POSES.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            cel=np.array(image.convert("RGBA"))
        row=rows[name]
        left,top=int(row[1]),int(row[2])
        # Preserve artwork coordinates while expanding the texture bounds to
        # accommodate the extended fingertips of the newly registered drawing.
        pad=max(0,left-int((146-20)/SCALE))
        padded=np.pad(cel,((0,0),(pad,0),(0,0)))
        result=fit_cel(padded,ref,left-pad,top,pose)
        changed=int(np.any(result!=padded,axis=2).sum())
        assert changed,pose
        assert not result[:,0,3].any(),f"Artwork clipped at left edge: {name}"
        # Keep the original art mesh dimensions and UVs. A separate narrow
        # extension carries the few pixels beyond its left boundary, with a
        # two-pixel overlap to cover raster sampling at the join.
        Image.fromarray(result[:,pad:]).save(path,optimize=True)
        extension_name=f"ExplainFingerExtension157_{pose:03}"
        if pad and result[:,:pad,3].any():
            extension=result[:,:pad+2].copy()
            extension[:,pad:,3]=np.rint(extension[:,pad:,3]*np.array([.65,.20])).astype(np.uint8)
            image=Image.fromarray(extension)
            box=image.getbbox()
            image.crop(box).save(work/f"{extension_name}.png",optimize=True)
            rows[extension_name]=[extension_name,str(left-pad+box[0]),str(top+box[1]),"99",str(pose)]
        edits.append({"motion_frame":pose-68,"sprite":name,"target_weight_and_xy":spec,
                      "left_margin_px":pad,"finger_extension":extension_name in rows,"changed_texels":changed})
    with (work/"sprites.csv").open("w",encoding="ascii",newline="") as stream:
        csv.writer(stream).writerows(rows.values())
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v156","tracking-v157")
                    .replace("追従 v156","追従 v157"),encoding="utf-8")
    write_json(preview/"edits.json",{"reference":NEW_ART.name,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
