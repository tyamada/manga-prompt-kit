"""Koyomi wave v3 artwork in the original 1024 by 1536 canvas."""
from pathlib import Path
import numpy as np
from PIL import Image

anchors=[.15,.22,.29,.36,.43,.56,.69,.82,.95,1.1325,1.315,1.4975,1.68,1.7975,1.915,2.0325,2.15]
times=[round((a+b)/2,6) for a,b in zip(anchors,anchors[1:])]
arts=sorted((Path(__file__).resolve().parent.parent/'wave-midpoints-v3').glob('wave-*.png'))
boxes=[(264,690,360,816),(237,620,401,717),(305,490,431,623),(348,412,478,553),
       (325,324,451,470),(320,296,458,448),(235,278,374,414),(287,268,435,411),
       (309,296,442,438),(326,369,471,510),(155,529,314,619),(161,628,293,725),
       (179,669,294,791),(245,714,332,855),(273,738,348,873),(278,746,341,877)]
wrists=[(314,680),(324,604),(326,608),(389,547),(373,478),(373,461),(328,423),(373,420),
        (378,449),(394,516),(309,547),(276,634),(274,669),(307,701),(327,726),(317,735)]

def centroid(art,box):
    a=np.asarray(Image.open(art).crop(box)).astype(float)
    mask=(a[:,:,3]>128)&(a[:,:,1]>130)&(a[:,:,0]-a[:,:,1]<86)&(a[:,:,0]>195)
    assert mask.sum()>1000
    return np.array(np.where(mask)[::-1]).mean(1)+box[:2]
