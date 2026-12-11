"""Inbetween the drawn fingers and register the sleeve folds for explain 02–03."""
from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image


# Corresponding thumb, finger tips/webs and wrist boundary in the two PSDs.
HAND_02 = [(170,325),(169,332),(176,340),(178,344),(172,352),(165,367),
           (172,363),(171,377),(180,370),(180,383),(188,377),(191,387),
           (197,378),(205,373),(208,362),(202,349),(188,336),(176,328)]
HAND_03 = [(152,357),(155,363),(165,363),(172,364),(164,373),(142,392),
           (149,394),(153,396),(156,396),(162,396),(169,396),(177,397),
           (193,393),(210,385),(215,377),(207,362),(188,354),(168,355)]
# Finger creases and the two palm creases. Texture is sampled into a common
# geometry before color is interpolated.
PALM_02 = [(179,356),(184,362),(190,369),(183,351),(191,355),(199,355),
           (177,367),(183,373),(192,378),(187,363),(198,364)]
PALM_03 = [(168,378),(178,382),(188,385),(179,370),(188,371),(199,368),
           (161,388),(171,390),(184,392),(181,378),(204,374)]

# Sleeve landmarks: bound the shoulder, register the two prominent folds,
# then follow the cuff lip and the rounded outside of the elbow.
SLEEVE_02 = [(228,212),(281,220),(259,244),(229,266),(276,264),(223,294),
             (268,295),(215,321),(248,320),(258,338),(221,326),(232,333),
             (240,348),(229,350),(216,341),(193,340),(200,350),(208,359),
             (210,375),(201,378),(219,383),(234,382),(247,374),(253,358),
             (273,347),(286,329),(279,299),(254,327)]
SLEEVE_03 = [(228,212),(281,220),(260,245),(233,270),(277,265),(231,297),
             (272,303),(228,334),(247,339),(263,356),(233,341),(248,349),
             (258,365),(243,370),(228,355),(201,350),(209,359),(215,369),
             (218,384),(210,389),(225,395),(243,401),(256,395),(264,380),
             (277,358),(287,333),(281,304),(254,350)]

ROI = (132, 207, 299, 417)
X0, Y0, X1, Y1 = ROI
HEIGHT, WIDTH = Y1-Y0, X1-X0
Y, X = np.indices((HEIGHT, WIDTH), dtype=np.float32)
PIXELS = np.stack((X+X0, Y+Y0), axis=-1).reshape(-1, 2)
SUPERSAMPLE = 4
SCALE = 64


@dataclass
class TurnPaint:
    color: np.ndarray
    distance: np.ndarray


def mix(a, b, t):
    return a + (b-a)*t


def control_loop(image, anchors):
    mask = (image[...,3]>=128).astype(np.uint8)
    contours,_ = cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    contour = max(contours,key=cv2.contourArea)[:,0].astype(float)
    indices = [np.linalg.norm(contour-point,axis=1).argmin() for point in anchors]
    loop = np.concatenate((contour,contour))
    initial = indices[0]
    indices = [i if i>=initial else i+len(contour) for i in indices]+[initial+len(contour)]
    if not all(i<j for i,j in zip(indices,indices[1:])):
        raise ValueError("Hand anchors must follow the same contour order")
    result=[]
    for i,j in zip(indices,indices[1:]):
        arc=loop[i:j+1]
        length=np.r_[0,np.linalg.norm(np.diff(arc,axis=0),axis=1).cumsum()]
        steps=np.linspace(0,length[-1],4,endpoint=False)
        result.extend(np.column_stack([np.interp(steps,length,arc[:,k]) for k in (0,1)]))
    return np.asarray(result)


def prepare(image, remove_outer_ink=False):
    mask=image[...,3]>=128
    distance=cv2.distanceTransform(mask.astype(np.uint8),cv2.DIST_L2,5)
    inside=(distance>2.2) if remove_outer_ink else mask
    _, labels=cv2.distanceTransformWithLabels((~inside).astype(np.uint8),cv2.DIST_L2,5,
                                               labelType=cv2.DIST_LABEL_PIXEL)
    palette=np.zeros((labels.max()+1,3),np.uint8)
    palette[labels[inside]]=image[inside,:3]
    outside=cv2.distanceTransform((~mask).astype(np.uint8),cv2.DIST_L2,5)
    return TurnPaint(palette[labels], distance-outside)


def radial(a, b):
    squared=((a[:,None,:]-b[None,:,:])**2).sum(axis=2)
    return squared*np.log(np.maximum(squared,1e-12))


def map_to_source(target, source, pixels):
    target=target/SCALE
    p=np.column_stack((np.ones(len(target)),target))
    kernel=radial(target,target)+np.eye(len(target))*.00005
    matrix=np.block([[kernel,p],[p.T,np.zeros((3,3))]])
    delta=np.vstack(((source/SCALE-target),np.zeros((3,2))))
    weights=np.linalg.solve(matrix,delta)
    pixel_units=pixels/SCALE
    basis=np.column_stack((radial(pixel_units,target),np.ones(len(pixels)),pixel_units))
    return (pixels + SCALE*basis@weights).astype(np.float32).reshape(HEIGHT,WIDTH,2)


def sample(paint, mapping, border=-128):
    color=cv2.remap(paint.color,mapping,None,cv2.INTER_LINEAR)
    distance=cv2.remap(paint.distance,mapping,None,cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_CONSTANT,borderValue=border)
    return color.astype(float),distance


def rgba(color, alpha):
    return Image.fromarray(np.dstack((np.clip(color,0,255),np.clip(alpha,0,255))).astype(np.uint8))


class PalmTurn:
    def __init__(self, hand_02, hand_03, sleeve_02, sleeve_03, points_02, points_03):
        self.hand=(prepare(hand_02,True),prepare(hand_03,True))
        self.sleeve=(prepare(sleeve_02),prepare(sleeve_03))
        self.loops=(control_loop(hand_02,HAND_02),control_loop(hand_03,HAND_03))
        self.hand_points=(np.vstack((self.loops[0],PALM_02,points_02[-1])),
                          np.vstack((self.loops[1],PALM_03,points_03[-1])))
        self.sleeve_points=(np.vstack((SLEEVE_02,points_02[1:])),
                            np.vstack((SLEEVE_03,points_03[1:])))

    def sleeve_frame(self, t):
        a,b=self.sleeve_points
        target=mix(a,b,t)
        color_a,d_a=sample(self.sleeve[0],map_to_source(target,a,PIXELS))
        color_b,d_b=sample(self.sleeve[1],map_to_source(target,b,PIXELS))
        distance=mix(d_a,d_b,t)
        # Give an unmatched fold less weight than a fold registered in
        # both drawings, while extending color continuously to the hem.
        opacity=np.clip(.55+distance*.9,0,1)*255
        return rgba(mix(color_a,color_b,t),opacity)

    def hand_frame(self, t):
        a,b=self.hand_points
        target=mix(a,b,t)
        color_a,_=sample(self.hand[0],map_to_source(target,a,PIXELS))
        color_b,_=sample(self.hand[1],map_to_source(target,b,PIXELS))
        color=mix(color_a,color_b,t)
        outline=mix(*self.loops,t)
        # Round the pixel stairs without filling the gaps between fingers.
        outline=.15*np.roll(outline,1,axis=0)+.70*outline+.15*np.roll(outline,-1,axis=0)
        contour=np.rint((outline-np.array([X0,Y0]))*SUPERSAMPLE).astype(np.int32)
        mask=np.zeros((HEIGHT*SUPERSAMPLE,WIDTH*SUPERSAMPLE),np.uint8)
        ink=np.zeros_like(mask)
        cv2.fillPoly(mask,[contour],255,lineType=cv2.LINE_AA)
        cv2.polylines(ink,[contour],True,255,4,lineType=cv2.LINE_AA)
        alpha=cv2.resize(mask,(WIDTH,HEIGHT),interpolation=cv2.INTER_AREA)
        line=cv2.resize(ink,(WIDTH,HEIGHT),interpolation=cv2.INTER_AREA)
        return rgba(mix(color,np.array([92,65,62]),line[...,None]/255*.86),np.maximum(alpha,line))

    def composite(self, backdrop, underpaint, t):
        result=Image.fromarray(backdrop)
        result.alpha_composite(underpaint)
        result.alpha_composite(self.sleeve_frame(t), (X0,Y0))
        result.alpha_composite(self.hand_frame(t), (X0,Y0))
        return result
