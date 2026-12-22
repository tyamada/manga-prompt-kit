"""Assign visible finger pixels to the five joints in the hand paintings."""
import math

import numpy as np
from PIL import Image

from palm_gesture import PalmPose, angle, basis, bind_arm

FINGERS=("Thumb","Index","Middle","Ring","Little")
LIMITS=(12,10,10,9,9)
# Each guide is a visible base, middle bend and tip. The open-palm
# marks follow the original wrist-registered pixels before reprojection.
REST=np.array([
    [(99,482),(97,504),(93,521)],
    [(94,501),(94,519),(99,530)],
    [(87,504),(90,528),(96,537)],
    [(82,504),(84,530),(91,545)],
    [(76,504),(78,533),(84,545)],
],float)
EDGE=np.array([
    [(82,480),(76,495),(75,512)],
    [(82,506),(79,529),(80,547)],
    [(87,508),(85,529),(84,551)],
    [(92,507),(91,529),(89,547)],
    [(96,503),(95,525),(94,536)],
],float)
OPEN=np.array([
    [(83,470),(76,478),(70,485)],
    [(84,479),(79,495),(80,515)],
    [(90,480),(84,500),(84,514)],
    [(96,479),(91,496),(91,508)],
    [(101,474),(99,489),(97,498)],
],float)


def current_open():
    bind=bind_arm()
    wrist=bind[2]
    rest=angle(bind[3]-wrist)
    old_width=1-.49*math.exp(-((1-.62)/.19)**2)
    old=basis(math.radians(171))@np.diag([1,old_width])@basis(-rest)
    new=PalmPose(bind,1).hand
    return wrist+(OPEN-wrist)@np.linalg.solve(new,old).T


def guides(name):
    if name=="HandL":
        mirrored=REST.copy()
        mirrored[:,:,0]=509-mirrored[:,:,0]
        mirrored[:,:,1]+=1
        return mirrored
    if name=="HandR":
        return REST
    if name=="HandRPresent":
        return current_open()
    t=int(name[-2:])/24
    if t<=.5:
        return REST+(EDGE-REST)*(2*t)
    return EDGE+(current_open()-EDGE)*(2*t-1)


def distance(points,a,b):
    v=b-a
    t=np.sum((points-a)*v,axis=2)/np.dot(v,v)
    return np.linalg.norm(points-(a+np.clip(t,0,1)[:,:,None]*v),axis=2),t


def split(name,image,palm_mask):
    import cv2

    data=np.asarray(image)
    ys,xs=np.indices(data.shape[:2])
    points=np.stack((xs,ys),axis=2)
    paths=guides(name)
    scores=[]
    for i,(base,mid,tip) in enumerate(paths):
        near,t=distance(points,base,mid)
        far,_=distance(points,mid,tip)
        score=np.minimum(near,far)
        eligible=(~palm_mask) if i else ((score<6.1)&((t>.12)|(~palm_mask)))|(~palm_mask)
        scores.append(np.where(eligible,score,np.inf))
    scores=np.asarray(scores)
    # Keep the original palm ownership except where the thumb has its own
    # readable silhouette. The other four fingers start below the shared seam.
    owner=scores.argmin(axis=0)+1
    owner[palm_mask&(owner!=1)]=0
    owner[palm_mask&~np.isfinite(scores[0])]=0
    alpha=data[:,:,3]
    solid=cv2.erode((alpha==255).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    output=[]
    for i in range(6):
        region=owner==i
        # Maintain opaque overlap at the knuckles and along internal finger
        # borders. It leaves the outer alpha and all original pixels intact.
        reach=9 if i==0 else 3
        overlap=cv2.dilate(region.astype(np.uint8),np.ones((reach,reach),np.uint8)).astype(bool)&solid
        layer=data.copy()
        layer[~(region|overlap),3]=0
        candidate=Image.fromarray(layer)
        if candidate.getchannel("A").getbbox() is None:
            raise ValueError(f"{name} has no visible pixels for finger {i}")
        output.append(candidate)
    combined=Image.new("RGBA",image.size)
    for layer in output:
        combined.alpha_composite(layer)
    visible=np.asarray(combined)
    if np.any(visible[:,:,3]!=alpha) or np.any(visible[alpha>0]!=data[alpha>0]):
        raise ValueError(f"{name} finger partition does not reconstruct the art")
    return output,paths
