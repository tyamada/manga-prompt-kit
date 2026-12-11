"""Register the painted shoulder and both adjacent hair edges on the way to idle."""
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


def smooth(value):
    x=np.clip(value,0,1)
    return x*x*(3-2*x)


def premultiply(image):
    out=np.asarray(image,dtype=np.float32)/255
    out[...,:3]*=out[...,3:]
    return out


class ShoulderReturn:
    def __init__(self, explain, idle):
        self.before=premultiply(explain)
        self.after=premultiply(idle)
        self.begin=np.asarray(EXPLAIN_04,dtype=float)
        self.end=np.asarray(IDLE,dtype=float)
        y,x=np.indices((HEIGHT,WIDTH),dtype=np.float32)
        x+=X0
        y+=Y0
        shoulder=(smooth((x-199)/13)*(1-smooth((x-286)/12))
                  *smooth((y-218)/14)*(1-smooth((y-337)/22)))
        lower_edge=(smooth((x-205)/9)*(1-smooth((x-226)/11))
                    *smooth((y-333)/8)*(1-smooth((y-351)/8)))
        self.weight=np.maximum(shoulder,lower_edge)[...,None]

    def apply(self, current, amount):
        target=mix(self.begin,self.end,amount)
        a=map_to_source(target,self.begin,PIXELS)
        b=map_to_source(target,self.end,PIXELS)
        start=cv2.remap(self.before,a,None,cv2.INTER_LINEAR)
        end=cv2.remap(self.after,b,None,cv2.INTER_LINEAR)
        painted=mix(start,end,amount)
        old=premultiply(current.crop((X0,Y0,X1,Y1)))
        merged=mix(old,painted,self.weight)
        np.divide(merged[...,:3],merged[...,3:],out=merged[...,:3],where=merged[...,3:]>0)
        current.paste(Image.fromarray(np.rint(np.clip(merged,0,1)*255).astype(np.uint8)),(X0,Y0))
        return current
