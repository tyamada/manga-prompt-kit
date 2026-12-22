"""Generate wrist-registered, single-silhouette hand cels for the palm-turn rig."""
from pathlib import Path
import csv

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "source" / "parts"
BOX = (46, 433, 128, 532)
POSES = (("HandRest", .26), ("HandEdge", .52), ("HandTurn", .78), ("HandPalm", 1.0))
STEPS = (12, 12, 12)
# Shared cuff anchor points first, then the thumb side, thumb tip, palm,
# three visible tip regions and the outer metacarpal edge. When fingers
# overlap these are silhouette correspondences, not anatomical observations.
LANDMARKS = {
    "HandRest": [(105,450),(98,445),(107,457),(102,474),(89,505),(91,477),
                 (90,516),(85,522),(80,525),(73,487)],
    "HandEdge": [(105,450),(98,445),(107,457),(100,467),(96,482),(90,476),
                 (85,498),(82,502),(80,504),(79,485)],
    "HandTurn": [(105,450),(98,445),(107,457),(93,460),(67,471),(90,475),
                 (88,498),(81,504),(76,503),(73,482)],
    "HandPalm": [(105,450),(98,445),(107,457),(93,454),(63,459),(88,471),
                 (86,497),(74,502),(66,500),(71,476)],
}

def tps(source, target, xy):
    # Inverse thin-plate spline. Pin the box boundary and the three wrist points.
    def kernel(a,b):
        dist=np.sum((a[:,None,:]-b[None,:,:])**2,axis=2)
        return dist*np.log(np.maximum(dist,1e-8))
    affine=np.column_stack((np.ones(len(target)),target))
    matrix=np.block([[kernel(target,target)+np.eye(len(target))*.035,affine],
                     [affine.T,np.zeros((3,3))]])
    rhs=np.vstack((source-target,np.zeros((3,2))))
    coeff=np.linalg.solve(matrix,rhs)
    displacement=np.column_stack((kernel(xy,target),np.ones(len(xy)),xy)) @ coeff
    return xy+displacement

def field(alpha):
    solid=(alpha>=.5).astype(np.uint8)
    inner=cv2.distanceTransform(solid,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    outer=cv2.distanceTransform(1-solid,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    return inner-outer+np.where(solid,-.5,.5)

def nearest_colors(rgba):
    rgb=rgba[:,:,:3].astype(np.float32)
    core=(rgba[:,:,3]>=220).astype(np.uint8)
    if not np.any(core):
        raise ValueError("Hand cel has no opaque interior")
    _,labels=cv2.distanceTransformWithLabels(1-core,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    palette=np.zeros((labels.max()+1,3),dtype=np.float32)
    palette[labels[core.astype(bool)]]=rgb[core.astype(bool)]
    return palette[labels]

def load_pose(name, row):
    canvas=Image.new("RGBA",(BOX[2]-BOX[0],BOX[3]-BOX[1]))
    with Image.open(PARTS/(name+".png")) as im:
        canvas.paste(im,(int(row[3])-BOX[0],int(row[4])-BOX[1]))
    rgba=np.asarray(canvas)
    h,w=rgba.shape[:2]
    points=np.array(LANDMARKS[name],dtype=np.float64)-np.array(BOX[:2])
    pins=np.array([(0,0),(w-1,0),(0,h-1),(w-1,h-1),(0,h/2),(w-1,h/2)])
    return np.vstack((points,pins)),nearest_colors(rgba),field(rgba[:,:,3]/255)

def warp(pose,target,xy,shape):
    source,colors,signed=pose
    source_xy=tps(source,target,xy).reshape(*shape,2).astype(np.float32)
    rgb=cv2.remap(colors,source_xy,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    sdf=cv2.remap(signed.astype(np.float32),source_xy,None,cv2.INTER_LINEAR,
                  borderMode=cv2.BORDER_CONSTANT,borderValue=-30)
    return rgb,sdf

def morph(a,b,t):
    h,w=a[2].shape
    gy,gx=np.mgrid[:h,:w]
    xy=np.column_stack((gx.ravel(),gy.ravel()))
    target=(1-t)*a[0]+t*b[0]
    rgb_a,shape_a=warp(a,target,xy,(h,w))
    rgb_b,shape_b=warp(b,target,xy,(h,w))
    signed=(1-t)*shape_a+t*shape_b
    alpha=np.clip(signed+.5,0,1)
    # The interior is opaque. Color is interpolated in the shared interior,
    # with a bias towards the nearer outline where the two line drawings differ.
    wa=(1-t)*np.clip(shape_a+.85,.08,1)
    wb=t*np.clip(shape_b+.85,.08,1)
    ratio=(wb/(wa+wb))[:,:,None]
    rgb=rgb_a*(1-ratio)+rgb_b*ratio
    rgba=np.concatenate((rgb,255*alpha[:,:,None]),axis=2).round().clip(0,255).astype(np.uint8)
    return Image.fromarray(rgba)

def generate():
    with (PARTS/"layers.csv").open() as stream:
        original=[row for row in csv.reader(stream) if not row[0].startswith("HandMorph")]
    lookup={row[0]:row for row in original}
    register=[]
    centers=[]
    for interval,((name_a,start),(name_b,end)) in enumerate(zip(POSES,POSES[1:])):
        a=load_pose(name_a,lookup[name_a])
        b=load_pose(name_b,lookup[name_b])
        centers.append((start,name_a))
        for i in range(1,STEPS[interval]):
            t=i/STEPS[interval]
            name=f"HandMorph{interval+1}_{i:02}"
            im=morph(a,b,t)
            box=im.getchannel("A").getbbox()
            im.crop(box).save(PARTS/(name+".png"))
            absolute=(box[0]+BOX[0],box[1]+BOX[1],box[2]+BOX[0],box[3]+BOX[1])
            register.append((name,"PalmPlaneR",350,*absolute))
            centers.append((start+(end-start)*t,name))
    centers.append(POSES[-1][::-1])
    with (PARTS/"layers.csv").open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream,lineterminator="\n").writerows(original+register)
    with (PARTS/"hand-visibility.csv").open("w",newline="",encoding="ascii") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("layer","pose","enter","exit"))
        for i,(center,name) in enumerate(centers):
            lo=(centers[i-1][0]+center)/2 if i else 0
            hi=(centers[i+1][0]+center)/2 if i+1<len(centers) else 1
            writer.writerow((name,f"{center:.8f}",f"{lo:.8f}",f"{hi:.8f}"))

if __name__=="__main__":
    generate()
