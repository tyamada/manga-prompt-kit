"""Re-register the original 02/03 forearm ink and individual finger outlines."""
import importlib.util
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
V6=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v6")
spec=importlib.util.spec_from_file_location("wave_v6_builder",V6/"source"/"prepare_v6.py")
base=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=base
spec.loader.exec_module(base)
explain=sys.modules["prepare_explain"]

# Middle fingertips set the forehand's local axis in the two original poses.
# The hands turn over between these keys, so the signed normal reverses.
FINGERTIPS=(np.array([244.,454.]),np.array([202.,185.]))


def read_painted(parts):
    layers=base.layers_for(parts)
    wrist_data=json.loads((base.PARTS/"verification.json").read_text(encoding="utf-8"))
    joints=np.array([wrist_data[parts]["arm_pivots_px"]["R"][n] for n in ("shoulder","elbow","wrist")])
    hand=explain.paint(explain.layer_images(layers,("Hand_R",)))
    cloth=explain.paint(explain.clean_sleeve(explain.layer_images(layers,explain.FORE)))
    return joints,hand,cloth


def registered_hand(hands,source_wrists,wrist,tip,u):
    length,axis,normal=explain.basis(tip-wrist)
    # The two drawings show opposite sides of the hand. Bring the fingers
    # edge-on near the turn and keep the wrist width attached to the cuff.
    blend=float(explain.smooth((u-.40)/.20))
    edge=float(np.exp(-((u-.46)/.17)**2))
    width=1-.64*edge
    x0=max(0,int(min(wrist[0],tip[0])-74));x1=min(base.W,int(max(wrist[0],tip[0])+74))
    y0=max(0,int(min(wrist[1],tip[1])-74));y1=min(base.H,int(max(wrist[1],tip[1])+74))
    y,x=np.indices((y1-y0,x1-x0),dtype=np.float32)
    offset=np.stack((x+x0-wrist[0],y+y0-wrist[1]),axis=2)
    along=offset@axis
    across=offset@normal
    taper=1-(1-width)*explain.smooth((along-5)/24)
    maps=[]
    for anchor,end in zip(source_wrists,FINGERTIPS,strict=True):
        n,source_axis,source_normal=explain.basis(end-anchor)
        mapping=anchor+(along*n/length)[...,None]*source_axis+(across/taper)[...,None]*source_normal
        maps.append(mapping.astype(np.float32))
    distances=[]
    colors=[]
    for hand,mapping in zip(hands,maps,strict=True):
        distances.append(cv2.remap(hand.distance,mapping,None,cv2.INTER_LINEAR,borderValue=-128))
        colors.append(cv2.remap(hand.pixels,mapping,None,cv2.INTER_LINEAR,borderValue=0))
    distance=(1-blend)*distances[0]+blend*distances[1]
    # Draw one set of interior lines at the crossover. Preserve fingertips
    # from the dominant original instead of mixing the two sets of ink.
    ink=colors[int(blend>=.5)]
    fill=(np.clip(distance*.8+.5,0,1)*255)[...,None]
    canvas=Image.new("RGBA",(base.W,base.H))
    canvas.alpha_composite(Image.fromarray(np.uint8(np.rint(np.concatenate((ink,fill),axis=2)))),(x0,y0))
    return canvas


def replace_motion(old_repaint):
    ref_a,ref_b=(read_painted(name) for name in ("wave-02","wave-03"))
    joints_a,hand_a,fore_a=ref_a
    joints_b,hand_b,fore_b=ref_b
    def paint_arm(from_arm,to_arm,progress,backing,outward):
        if not outward or progress<=.063 or progress>=.9375:
            return old_repaint(from_arm,to_arm,progress,backing,outward)
        joints,u,angle,aa,ab=base.arc(from_arm,to_arm,progress,outward)
        # Re-register the folds from both painted sleeves within the
        # original v6 cloth contour. Leave the cuff and hair silhouette intact.
        fold=float(explain.smooth((u-.17)/.70))
        clean_fore=base.mix_shape(fore_a,fore_b,base.relative_mapping(joints_a,joints,1),
                                  base.relative_mapping(joints_b,joints,1),fold,exact_colors=True)
        tip=base.hand_tip(from_arm,to_arm,joints,u,angle,aa,ab)
        hand=registered_hand((hand_a,hand_b),(joints_a[-1],joints_b[-1]),joints[-1],tip,u)
        before,_=old_repaint(from_arm,to_arm,progress,backing,outward)
        after=before.copy()
        elbow,wrist=joints[1:]
        length,axis,side=explain.basis(wrist-elbow)
        along=(base.X-elbow[0])*axis[0]+(base.Y-elbow[1])*axis[1]
        across=np.abs((base.X-elbow[0])*side[0]+(base.Y-elbow[1])*side[1])
        sleeve=np.asarray(clean_fore)
        r,g,b=before[...,:3].astype(np.int16).transpose(2,0,1)
        cloth=(b>r+3)&(r>95)&(g>90)
        inner=explain.smooth((along-3)/8)*(1-explain.smooth((along-(length-17))/8))
        near=1-explain.smooth((across-21)/9)
        onset=float(explain.smooth((progress-.063)/.11))
        weight=.88*onset*inner*near*(sleeve[...,3]/255)*cloth*(before[...,3]>175)
        after[...,:3]=np.uint8(np.rint(before[...,:3]*(1-weight[...,None])+
                                   sleeve[...,:3]*weight[...,None]))
        if progress>=.18:
            # The silhouette and all fingertip strokes come from one
            # registered hand. Keep the v6 cuff up to the wrist.
            _,axis_hand,_=explain.basis(tip-wrist)
            dist=(base.X-wrist[0])*axis_hand[0]+(base.Y-wrist[1])*axis_hand[1]
            radius=np.hypot(base.X-wrist[0],base.Y-wrist[1])
            remove=explain.smooth((dist+3)/5)*explain.smooth((along-length+10)/8)
            remove*=1-explain.smooth((radius-88)/14)
            r,g,b=before[...,:3].astype(np.int16).transpose(2,0,1)
            skin=(r>144)&(r-g>17)&(g-b>2)&(before[...,3]>35)&(remove>.03)
            ink=cv2.dilate(skin.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
            scene=Image.fromarray(base.combine(after,backing,remove*ink))
            scene.alpha_composite(hand)
            after=np.array(scene)
        return after,joints

    return paint_arm


def main():
    base.repaint_arm=replace_motion(base.repaint_arm)
    base.main()
    path=Path(sys.argv[2])/"TrackingModel.java"
    code=path.read_text(encoding="utf-8")
    code=code.replace('tracking-v6";','tracking-v7";').replace("表情・追従 v6","表情・追従 v7")
    path.write_text(code,encoding="utf-8")


if __name__=="__main__":
    main()
