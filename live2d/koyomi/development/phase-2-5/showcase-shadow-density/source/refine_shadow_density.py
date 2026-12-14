"""Adjust the interior color of the registered shadow, preserving its edges."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

from render_fullbody import load_core
from verify_sleeves import motion,pose
from transfer_chest_tone import remap_to_torso,smoothstep

# Registered canvas: left/right upper shadow, left/right lower shadow.
# Each box lists the outer bounds and the full-strength interval on both axes.
FILL=(
    ((460,471,492,502),(550,555,573,578),(91,28,30),.033),
    ((519,530,550,562),(549,555,576,582),(115,36,34),.031),
    ((464,473,491,501),(617,622,635,641),(235,53,32),.034),
    ((520,527,548,557),(614,620,632,639),(165,62,55),.021),
)

def weights(a,b,c,d,grid):
    return smoothstep(a,b,grid)*(1-smoothstep(c,d,grid))


def refine(runtime,adapter,old,output):
    cubism=load_core(adapter)
    model=cubism.Model(runtime)
    _,curves=motion(cubism,runtime,"gestures-showcase")
    points=model.update(pose(curves,4.35))["Torso"]
    xy=(points*np.array([512,-512])+[512,768]).astype(np.float32)
    atlas,coords,faces=model.meshes[model.names.index("Torso")]
    prior=Image.open(old).convert("RGBA")
    w,h=prior.size
    iu,iv=np.meshgrid(np.linspace(0,w,9),np.linspace(0,h,17))
    uv=np.stack((iu.ravel(),iv.ravel()),axis=-1).astype(np.float32)
    sampled=remap_to_torso(atlas[:,:,1].astype(np.float32),coords,uv,faces,w,h)
    # Avoid transferring shade density onto the button or fold linework.
    import cv2
    closed=cv2.morphologyEx(sampled,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    preserve_line=1-.85*smoothstep(2,18,closed-sampled)
    y,x=np.ogrid[:1536,:1024]
    for horiz,vertical,rgb,strength in FILL:
        field=(weights(*horiz,x)*weights(*vertical,y)).astype(np.float32)
        mask=remap_to_torso(field,xy,uv,faces,w,h)
        rgba=np.zeros((h,w,4),np.uint8)
        rgba[:,:,:3]=rgb
        rgba[:,:,3]=np.rint(mask*preserve_line*strength*255).astype(np.uint8)
        prior=Image.alpha_composite(prior,Image.fromarray(rgba))
    prior.save(output)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for field in ("runtime","adapter","old","output"):
        cli.add_argument(field,type=Path)
    a=cli.parse_args()
    refine(a.runtime,a.adapter,a.old,a.output)
