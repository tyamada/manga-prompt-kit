"""Prepare wrist-aligned artwork for the two palm transitions and the upturned palm."""
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

sheet=np.array(Image.open(sys.argv[1]).convert('RGBA'),dtype=np.float32)/255
targets=(
    ('HandRPalmBridge1',65,127,.10,38),
    ('HandRPalmBridge2',58,116,.082,35),
    ('HandRPalmUp',53,109,.068,33),
)
for source,(name,width,height,wrist_fraction,wrist_width) in zip(np.array_split(sheet,3,axis=1),targets):
    source=source.copy()
    alpha=np.clip((source[:,:,3]-.21)/.71,0,1)
    opaque=(alpha>=.75).astype(np.uint8)
    _,labels,stats,_=cv2.connectedComponentsWithStats(opaque)
    label=1+int(stats[1:,-1].argmax())
    left,top,source_width,source_height,_=stats[label]
    main_patch=np.uint8(labels==label)
    alpha[cv2.dilate(main_patch,np.ones((5,5),np.uint8))==0]=0
    wrist_y=top+source_height*wrist_fraction
    wrist_x=np.flatnonzero(main_patch[round(wrist_y)])
    center_x=(wrist_x[0]+wrist_x[-1])/2
    sw=wrist_x[-1]-wrist_x[0]+1
    scale_x=width/source_width
    scale_y=height/source_height
    # Keep the root centered under the cuff and the wrist hidden inside it.
    # Ramp back to the authored hand width below the cuff overlap.
    y,x=np.mgrid[0:154,0:124].astype(np.float32)
    d=y-24
    blend=np.clip((20-d)/18,0,1)
    blend=blend**2*(3-2*blend)
    local_scale_x=scale_x+(wrist_width/sw-scale_x)*blend
    source[:,:,:3]*=alpha[:,:,None]
    source[:,:,3]=alpha
    mapped=cv2.remap(source,(center_x+(x-70)/local_scale_x).astype(np.float32),
        (wrist_y+d/scale_y).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    mapped[:,:,:3]/=np.maximum(mapped[:,:,3:],1e-6)
    skin=np.clip((mapped[:,:,0]-.57)/.33,0,1)
    mapped[:,:,1]+=.022*skin
    mapped[:,:,2]+=.020*skin
    Image.fromarray(np.uint8(np.clip(mapped,0,1)*255+.5)).save(Path('layers')/f'{name}.png')
