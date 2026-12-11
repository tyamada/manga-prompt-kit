"""Register upper sleeve, shading and adjacent hair between painted poses."""
import cv2
import numpy as np
from PIL import Image

from palm_turn import HEIGHT, PIXELS, WIDTH, X0, X1, Y0, Y1, map_to_source, mix


# Match the outside shoulder, the top edge of the blouse, the sleeve seam,
# and the two sides of the front lock. The last row blends into the rigged elbow.
EXPLAIN_04 = [
    (210,218),(244,218),(279,219),(292,220),(242,236),(243,244),
    (251,240),(264,236),(279,231),(237,257),(233,276),(228,299),
    (224,319),(222,338),(243,248),(252,269),(263,292),(264,314),
    (267,332),(277,252),(275,275),(272,301),(273,321),(279,338),
    (291,351),(292,300),(291,267),(215,314),(208,340),(221,356),
    (244,358),(263,358),(284,361),(297,359),
]
IDLE = [
    (210,218),(241,218),(278,219),(292,220),(236,236),(234,247),
    (244,243),(259,239),(274,233),(230,259),(226,277),(224,299),
    (223,319),(222,338),(236,249),(244,269),(254,291),(256,313),
    (262,333),(271,252),(269,275),(266,301),(269,322),(277,339),
    (290,351),(289,300),(289,267),(214,314),(207,340),(221,356),
    (244,358),(263,358),(284,361),(297,359),
]
EXPLAIN_01 = [
    (210,218),(244,218),(279,219),(292,220),(241,232),(240,243),
    (248,238),(262,235),(279,228),(235,256),(228,276),(218,300),
    (206,317),(202,330),(246,249),(251,270),(260,291),(262,308),
    (251,331),(277,252),(274,275),(270,302),(269,322),(275,339),
    (289,350),(292,300),(291,267),(201,312),(192,336),(204,350),
    (228,350),(253,352),(281,358),(297,359),
]


def smooth(value):
    x=np.clip(value,0,1)
    return x*x*(3-2*x)


def premultiply(image):
    out=np.asarray(image,dtype=np.float32)/255
    out[...,:3]*=out[...,3:]
    return out


def signed_alpha(image):
    mask=(image[...,3]>=128).astype(np.uint8)
    return (cv2.distanceTransform(mask,cv2.DIST_L2,5)
            -cv2.distanceTransform(1-mask,cv2.DIST_L2,5))


class ShoulderPatch:
    def __init__(self, before, after, raising=False):
        self.before=premultiply(before)
        self.after=premultiply(after)
        begin,end=(IDLE,EXPLAIN_01) if raising else (EXPLAIN_04,IDLE)
        self.begin=np.asarray(begin,dtype=float)
        self.end=np.asarray(end,dtype=float)
        self.outer_distance=(signed_alpha(before),signed_alpha(after)) if raising else None
        y,x=np.indices((HEIGHT,WIDTH),dtype=np.float32)
        x+=X0
        y+=Y0
        left=199-12*smooth((y-277)/55) if raising else 199
        shoulder=(smooth((x-left)/13)*(1-smooth((x-286)/12))
                  *smooth((y-218)/14)*(1-smooth((y-337)/22)))
        lower_edge=(smooth((x-205)/9)*(1-smooth((x-226)/11))
                    *smooth((y-333)/8)*(1-smooth((y-351)/8)))
        self.weight=np.maximum(shoulder,lower_edge)[...,None]
        self.fold_zone=(smooth((x-205)/10)*(1-smooth((x-252)/10))
                        *smooth((y-303)/13)*(1-smooth((y-352)/11)))[...,None] if raising else None

    def lead_elbow_fold(self, painted, start, end, amount):
        # Transport broad shading with the forearm, but stagger the fine
        # crease ink: the hanging crease fades before the bend crease appears.
        soft_start=cv2.GaussianBlur(start[...,:3],(0,0),2.1)
        soft_end=cv2.GaussianBlur(end[...,:3],(0,0),2.1)
        color=mix(soft_start,soft_end,smooth((amount-.03)/.65))
        hanging=(1-smooth((amount-.07)/.34))*(start[...,:3]-soft_start)
        bent=smooth((amount-.32)/.34)*(end[...,:3]-soft_end)
        # Keep this operation inside light fabric, away from the hair edge.
        fabric=smooth((np.minimum(soft_start[...,:1],soft_end[...,:1])-.45)/.16)
        strength=self.fold_zone*fabric*np.sin(np.pi*amount)**.35
        return mix(painted,color+hanging+bent,strength)

    def apply(self, current, amount):
        target=mix(self.begin,self.end,amount)
        a=map_to_source(target,self.begin,PIXELS)
        b=map_to_source(target,self.end,PIXELS)
        start=cv2.remap(self.before,a,None,cv2.INTER_LINEAR)
        end=cv2.remap(self.after,b,None,cv2.INTER_LINEAR)
        painted=mix(start,end,amount)
        if self.outer_distance is not None:
            painted[...,:3]=self.lead_elbow_fold(painted[...,:3],start,end,amount)
            start_edge=cv2.remap(self.outer_distance[0],a,None,cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT,borderValue=-128)
            end_edge=cv2.remap(self.outer_distance[1],b,None,cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_CONSTANT,borderValue=-128)
            new_alpha=np.clip(.5+.72*mix(start_edge,end_edge,amount),0,1)
            ratio=np.divide(new_alpha,painted[...,3],out=np.zeros_like(new_alpha),where=painted[...,3]>0)
            painted[...,:3]*=ratio[...,None]
            painted[...,3]=new_alpha
        old=premultiply(current.crop((X0,Y0,X1,Y1)))
        merged=mix(old,painted,self.weight)
        np.divide(merged[...,:3],merged[...,3:],out=merged[...,:3],where=merged[...,3:]>0)
        current.paste(Image.fromarray(np.rint(np.clip(merged,0,1)*255).astype(np.uint8)),(X0,Y0))
        return current
