"""Soften the tonal band on the returning forearms while retaining their lines."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

WINDOW = (61, 70)


def smooth(t):
    u = np.clip(t,0,1)
    return u*u*(3-2*u)


def masked_blur(luma,mask,sx,sy):
    weight = cv2.GaussianBlur(mask,(0,0),sx,sy)
    filtered = cv2.GaussianBlur(luma*mask,(0,0),sx,sy)
    return filtered/np.maximum(weight,1e-4)


def shade(art,frame,crop,rigs):
    x0,y0,_,_ = crop
    y,x = np.indices(art.shape[:2],dtype=np.float32)
    x += x0
    y += y0
    pose = smooth((frame-58)/13)
    envelope = smooth((frame-60)/4)*smooth((71-frame)/1.5)
    color = art[:,:,:3].astype(np.float32)
    luma = cv2.cvtColor(color,cv2.COLOR_RGB2GRAY)
    # These colors and opacity select the lavender cloth, excluding skin,
    # the navy skirt and hair. Pull the grade away from the outer ink.
    material = ((color[:,:,0]>117)&(color[:,:,2]>=color[:,:,0]-5)&
                (art[:,:,3]==255)).astype(np.uint8)
    depth = cv2.distanceTransform(material,cv2.DIST_L2,5)
    output = art.copy()
    for side in ("R","L"):
        a = rigs["bow-04"]["arm_pivots_px"][side]
        b = rigs["idle"]["arm_pivots_px"][side]
        elbow,wrist = (np.asarray(a[name])+(np.asarray(b[name])-a[name])*pose
                       for name in ("elbow","wrist"))
        midline = elbow[0]+(wrist[0]-elbow[0])*np.clip((y-elbow[1])/(wrist[1]-elbow[1]),0,1)
        region = (np.abs(x-midline)<21)&(y>=408)&(y<=493)
        mask = (material*region).astype(np.float32)
        existing = masked_blur(luma,mask,2.3,1.05)
        # Use the undisturbed fabric above and below the band as anchors.
        # Sample in forearm coordinates so the tone follows the sleeve.
        upper,lower = 423,478
        relative = (y-upper)/(lower-upper)
        left = np.clip(np.rint(x-x0-midline+midline[upper-y0,0]),0,art.shape[1]-1).astype(int)
        right = np.clip(np.rint(x-x0-midline+midline[lower-y0,0]),0,art.shape[1]-1).astype(int)
        anchor_tone = masked_blur(luma,mask,4.0,3.0)
        upper_row = anchor_tone[upper-y0]
        lower_row = anchor_tone[lower-y0]
        upper_tone = np.maximum(upper_row[left],190)
        lower_tone = np.maximum(lower_row[right],190)
        u = smooth(relative)
        broad = upper_tone*(1-u)+lower_tone*u-10*np.sin(np.pi*np.clip(relative,0,1))
        # Move only the lower-frequency shade toward the broad gradient,
        # retaining the crease detail in the residual. The cuff is below
        # this envelope and is never touched.
        weight = (envelope*smooth((y-420)/14)*smooth((482-y)/12)*
                  smooth((21-np.abs(x-midline))/8)*smooth((depth-1)/3)*mask)
        delta = np.clip((broad-existing)*1.15,-20,62)*weight
        change = weight>0
        updated = np.clip(np.rint(color+delta[...,None]),0,255).astype(np.uint8)
        output[change,:3] = updated[change]
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("parts",type=Path)
    args = parser.parse_args()
    meta = json.loads((args.work/"frames.json").read_text(encoding="utf-8"))
    rigs = json.loads((args.parts/"verification.json").read_text(encoding="utf-8"))
    for frame in range(WINDOW[0],WINDOW[1]+1):
        path = args.work/f"Bow{meta['frames'][frame]:02d}.png"
        with Image.open(path) as image:
            data = np.array(image.convert("RGBA"))
        Image.fromarray(shade(data,frame,meta["crop"],rigs)).save(path,compress_level=3)


if __name__=="__main__":
    main()
