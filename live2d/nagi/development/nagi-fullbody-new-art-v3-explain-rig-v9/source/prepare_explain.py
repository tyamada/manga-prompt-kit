"""Render one inbetween sleeve, cuff and hand from the layered reference art."""
import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage
from palm_turn import PalmTurn
from shoulder_patch import ShoulderPatch

SIZE = (640, 1024)
PATCH = (96, 198, 304, 612)
FPS = 30
LAST = 84
# These peaks are the original 0.48, 0.83, 1.20 and 2.10 second poses,
# rounded to their nearest output frame; the duration and idle hold are kept.
KEYS = [(0, "idle"), (4, "idle"), (14, "explain-01"), (25, "explain-02"),
        (36, "explain-03"), (50, "explain-03"), (63, "explain-04"), (76, "idle"), (84, "idle")]
UPPER = ("UpperSleeve_R",)
FORE = ("ForeSleeve_ElbowOverlap_R", "ForeSleeve_R", "ForeSleeve_CuffOverlap_R")
CUFF_HAND = ("WristSkin_UnderCuff_R", "Cuff_R", "Hand_R")
Y, X = np.indices(SIZE[::-1], dtype=np.float32)
PIXELS = np.stack((X, Y), axis=-1)


@dataclass
class Paint:
    pixels: np.ndarray
    distance: np.ndarray


@dataclass
class Pose:
    canvas: np.ndarray
    arm_alpha: np.ndarray
    upper: Paint
    fore: Paint
    cuff_hand: Paint
    points: np.ndarray
    hand_tip: np.ndarray


@dataclass
class RaiseStage:
    hand_01: Paint
    hand_02: Paint
    cuff_01: Paint
    cuff_02: Paint
    hair: np.ndarray

    def render(self, backdrop, source, destination, target, amount):
        a, b = source.points[-1], destination.points[-1]
        wrist = target[-1]
        # Use the long finger axes rather than the centroid of the entire hand.
        # The second drawing supplies the visible separated fingers as the
        # palm comes into view, while the wrist stays on the shared trajectory.
        direction_01 = np.array([146,523])-a
        direction_02 = np.array([177,378])-b
        angle_01 = np.arctan2(direction_01[1],direction_01[0])
        angle_02 = np.arctan2(direction_02[1],direction_02[0])
        theta = blend(angle_01,angle_02,amount)
        direction = np.array([np.cos(theta),np.sin(theta)])
        length = blend(np.linalg.norm(direction_01),np.linalg.norm(direction_02),amount)
        face = float(smooth((amount-.20)/.33))
        left = hand_mapping(a,direction_01,wrist,direction,length,1-.24*np.sin(np.pi*face))
        right = hand_mapping(b,direction_02,wrist,direction,length,.64+.36*amount)
        hand = mix_shape(self.hand_01,self.hand_02,left,right,face,exact_colors=True)

        cuff=registered_cuff(self.cuff_01,self.cuff_02,source.points,destination.points,target,amount)
        plate=Image.fromarray(backdrop)
        hair=self.hair.copy()
        hair[...,3]=np.rint(hair[...,3]*np.sin(np.pi*amount)**.55).astype(np.uint8)
        plate.alpha_composite(Image.fromarray(hair))
        return plate,cuff,hand


@dataclass
class ReturnStage:
    hand_03: Paint
    hand_04: Paint
    cuff_03: Paint
    cuff_04: Paint
    hair: np.ndarray

    def render(self, backdrop, source, destination, target, amount):
        a,b=source.points[-1],destination.points[-1]
        wrist=target[-1]
        direction_03=np.array([151,387])-a
        direction_04=np.array([164,491])-b
        theta=blend(np.arctan2(direction_03[1],direction_03[0]),
                    np.arctan2(direction_04[1],direction_04[0]),amount)
        direction=np.array([np.cos(theta),np.sin(theta)])
        length=blend(np.linalg.norm(direction_03),np.linalg.norm(direction_04),amount)
        # Uncurl into the hanging drawing early enough that its finger tips
        # stay crisp at the start of the return, even at a shallow angle.
        face=float(smooth((amount-.16)/.29))
        left=hand_mapping(a,direction_03,wrist,direction,length,1-.18*np.sin(np.pi*face))
        right=hand_mapping(b,direction_04,wrist,direction,length,.86+.14*amount)
        hand=mix_shape(self.hand_03,self.hand_04,left,right,face,exact_colors=True)
        cuff=registered_cuff(self.cuff_03,self.cuff_04,source.points,destination.points,target,
                             amount,exact_colors=True)
        cuff=restore_cuff_edge(cuff,wrist,amount)
        plate=Image.fromarray(backdrop)
        hair=self.hair.copy()
        hair[...,3]=np.rint(hair[...,3]*np.sin(np.pi*amount)**.55).astype(np.uint8)
        plate.alpha_composite(Image.fromarray(hair))
        return plate,cuff,hand


def layer_images(layers, names):
    result = Image.new("RGBA", SIZE)
    for name in names:
        item = layers.get(name)
        if item is not None:
            result.alpha_composite(item.topil().convert("RGBA"), (item.left, item.top))
    return np.asarray(result)


def paint(image):
    mask = image[..., 3] > 110
    outside, labels = cv2.distanceTransformWithLabels((~mask).astype(np.uint8), cv2.DIST_L2, 5,
                                                        labelType=cv2.DIST_LABEL_PIXEL)
    inside = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    colors = np.zeros((int(labels.max()) + 1, 3), np.uint8)
    colors[labels[mask]] = image[mask, :3]
    return Paint(colors[labels], (inside-outside).astype(np.float32))


def clean_sleeve(image):
    image = image.copy()
    # The PSD's outer cut contains several dark hair pixels next to the
    # upper sleeve. Only keep strokes adjacent to the light garment.
    bright = (image[...,3] > 90) & (image[...,0] > 127)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(bright.astype(np.uint8))
    if count < 2:
        raise ValueError("Missing sleeve fabric")
    main = labels == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    boundary = cv2.dilate(main.astype(np.uint8),np.ones((5,5),np.uint8))
    image[...,3] = np.where(boundary > 0,image[...,3],0)
    return image


def load_pose(art, parts, guides, name):
    canvas = np.array(Image.open(art / f"{name}.png").convert("RGBA"))
    layers = {item.name:item for item in PSDImage.open(parts/"psd"/f"{name}.psd")}
    upper = layer_images(layers, UPPER)
    fore = layer_images(layers, FORE)
    cuff_hand = layer_images(layers, CUFF_HAND)
    hand = layer_images(layers, CUFF_HAND[-1:])
    whole = layer_images(layers, UPPER + FORE + CUFF_HAND)
    points = np.array([guides[name]["arm_pivots_px"]["R"][k]
                       for k in ("shoulder", "elbow", "wrist")], np.float32)
    y, x = np.where(hand[..., 3] > 180)
    samples = np.stack((x, y), axis=1)
    radial = np.linalg.norm(samples-points[-1], axis=1)
    tip = samples[radial >= np.quantile(radial, .83)].mean(axis=0)
    return Pose(canvas, whole[..., 3], paint(clean_sleeve(upper)), paint(clean_sleeve(fore)),
                paint(cuff_hand), points, tip)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def blend(a, b, amount):
    return a*(1-amount)+b*amount


def basis(delta):
    length = max(1, np.linalg.norm(delta))
    unit = delta / length
    return length, unit, np.array([-unit[1], unit[0]])


def relative_mapping(source, target, index, keep_width=True):
    sa, sb = source[index:index+2]
    ta, tb = target[index:index+2]
    length, along, side = basis(tb-ta)
    source_length, source_along, source_side = basis(sb-sa)
    offset = PIXELS-ta
    fraction = (offset @ along)/length
    across = offset @ side
    scale = 1 if keep_width else source_length/length
    return (sa + (fraction*source_length)[..., None]*source_along
            + (across*scale)[..., None]*source_side)


def distal_map(source_wrist, source_hint, wrist, hint, keep_width):
    return relative_mapping(np.stack((source_wrist, source_hint)), np.stack((wrist, hint)),
                            0, keep_width)


def hand_mapping(source_wrist, source_direction, wrist, direction, length, width):
    source_length,source_axis,source_side=basis(source_direction)
    side=np.array([-direction[1],direction[0]])
    offset=PIXELS-wrist
    return (source_wrist+(offset@direction)[...,None]*source_axis*(source_length/length)
            +(offset@side)[...,None]*source_side/width)


def registered_cuff(a,b,source,destination,target,amount,exact_colors=False):
    wrist=target[-1]
    _,target_axis,_=basis(target[-2]-wrist)
    def cuff_map(joints):
        local_wrist=joints[-1]
        _,local_axis,_=basis(joints[-2]-local_wrist)
        return distal_map(local_wrist,local_wrist+local_axis*26,wrist,wrist+target_axis*26,True)
    return mix_shape(a,b,cuff_map(source),cuff_map(destination),amount,exact_colors=exact_colors)


def restore_cuff_edge(image,wrist,amount):
    rgba=np.asarray(image).copy()
    distance=cv2.distanceTransform((rgba[...,3]>=128).astype(np.uint8),cv2.DIST_L2,5)
    # Shade the existing inside edge; the alpha contour stays untouched.
    rim=np.clip(2.05-distance,0,1)*(distance>0)
    near=1-smooth((np.hypot(X-wrist[0],Y-wrist[1])-22)/9)
    weight=rim*near*.37*np.sin(np.pi*amount)
    rgba[...,:3]=np.rint(blend(rgba[...,:3],np.array([106,91,114]),weight[...,None])).astype(np.uint8)
    return Image.fromarray(rgba)


def close_outer_sleeve_cut(image,amount):
    """Continue the sleeve edge through the short cut beside the blue hair."""
    strength=float(smooth((amount-.71)/.11))
    if strength==0:
        return image
    rgba=np.asarray(image).copy()
    # Follow the sloped outside edge between the intact parts of the sleeve.
    # Leave the dark edge itself and the back hair outside this narrow strip.
    edge=208.5-.27*(Y-340)-13*(amount-.9)
    across=X-edge
    window=(smooth((across-.65)/1.35)*(1-smooth((across-7)/3))
            *smooth((Y-337)/2.5)*(1-smooth((Y-348)/4)))
    rgb=rgba[...,:3].astype(np.float32)
    red, blue=rgb[...,0],rgb[...,2]
    notch=(1-smooth((red-118)/39))*smooth((blue-red-3)/14)
    # Sample the adjoining painted cloth at the same height so the color
    # and fold shading meet the existing sleeve under the cuff.
    fabric=cv2.remap(rgb,(edge+9+.27*across).astype(np.float32),(Y+.45).astype(np.float32),
                     cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    weight=(window*notch*strength)[...,None]
    rgba[...,:3]=np.rint(blend(rgb,fabric,weight)).astype(np.uint8)
    return Image.fromarray(rgba)


def prepare_raising(start, end):
    cuff=CUFF_HAND[:-1]
    source_hair=layer_images(end,("RearHair",))
    hair=source_hair.copy()
    # Only use the painted lock immediately behind the elbow. Preserve the
    # separate strands and the open silhouette below the sleeve.
    limits=(smooth((X-199)/13)*(1-smooth((X-239)/12))
            *smooth((Y-365)/15)*(1-smooth((Y-417)/17)))
    hair[...,3]=np.rint(hair[...,3]*limits).astype(np.uint8)
    # Continue the original dark lock up to the moving sleeve. Limit the
    # extension to the root of the opening so the lower strands stay separate.
    shifted=cv2.remap(source_hair,(X+10).astype(np.float32),(Y+6).astype(np.float32),
                      cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    left=202+.43*np.maximum(Y-389,0)
    root=(smooth((X-left)/3)*(1-smooth((X-225)/6))
          *smooth((Y-375)/7)*(1-smooth((Y-398)/10)))
    shifted[...,3]=np.rint(shifted[...,3]*root).astype(np.uint8)
    inner=cv2.remap(source_hair,(X+17).astype(np.float32),(Y+4).astype(np.float32),
                    cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    join=(smooth((X-207)/5)*(1-smooth((X-221)/5))
          *smooth((Y-376)/6)*(1-smooth((Y-394)/9)))
    inner[...,3]=np.rint(inner[...,3]*join).astype(np.uint8)
    backing=Image.fromarray(inner)
    backing.alpha_composite(Image.fromarray(shifted))
    backing.alpha_composite(Image.fromarray(hair))
    return RaiseStage(paint(layer_images(start,("Hand_R",))),paint(layer_images(end,("Hand_R",))),
                      paint(layer_images(start,cuff)),paint(layer_images(end,cuff)),np.asarray(backing))


def prepare_return(start,end):
    cuff=CUFF_HAND[:-1]
    hair_03=layer_images(start,("RearHair",))
    hair_04=layer_images(end,("RearHair",))
    # Extend the dark root of the lock under the returning elbow, using
    # the corresponding painted strands on both sides of this transition.
    nearby=cv2.remap(hair_03,(X+13).astype(np.float32),(Y+1).astype(np.float32),
                     cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    under=cv2.remap(hair_04,(X+22).astype(np.float32),(Y+18).astype(np.float32),
                    cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    left=200+.34*np.maximum(Y-402,0)
    fix=(smooth((X-left)/4)*(1-smooth((X-225)/7))
         *smooth((Y-394)/7)*(1-smooth((Y-415)/11)))
    for pixels in (nearby,under):
        pixels[...,3]=np.rint(pixels[...,3]*fix).astype(np.uint8)
    root=cv2.remap(hair_03,(X+17).astype(np.float32),(Y+4).astype(np.float32),
                   cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    join=(smooth((X-205)/4)*(1-smooth((X-220)/5))
          *smooth((Y-396)/6)*(1-smooth((Y-413)/7)))
    root[...,3]=np.rint(root[...,3]*join).astype(np.uint8)
    backing=Image.fromarray(root)
    backing.alpha_composite(Image.fromarray(under))
    backing.alpha_composite(Image.fromarray(nearby))
    return ReturnStage(paint(layer_images(start,("Hand_R",))),paint(layer_images(end,("Hand_R",))),
                       paint(layer_images(start,cuff)),paint(layer_images(end,cuff)),np.asarray(backing))


def mix_shape(a, b, map_a, map_b, amount, exact_colors=False):
    def remap(channel, mapping, border):
        return cv2.remap(channel, mapping.astype(np.float32), None, cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=border)

    d1 = remap(a.distance, map_a, -128)
    d2 = remap(b.distance, map_b, -128)
    # Interpolate one zero crossing for the shape. The gradients of two
    # silhouettes never enter the final image as two transparent copies.
    distance = blend(d1, d2, amount)
    c1 = remap(a.pixels, map_a, 0)
    c2 = remap(b.pixels, map_b, 0)
    edge_preference = smooth((d2-d1+5)/10)
    if exact_colors:
        color_amount=np.clip(amount+(edge_preference-.5)*1.8*amount*(1-amount),0,1)
    else:
        color_amount=edge_preference*.45+.55*amount
    color = blend(c1, c2, color_amount[..., None])
    alpha = np.clip(distance*.72+.5, 0, 1)*255
    return Image.fromarray(np.dstack((color, alpha)).astype(np.uint8))


def clean_backplate(poses):
    idle = poses["idle"]
    under = idle.canvas.copy()
    region = cv2.dilate((idle.arm_alpha > 40).astype(np.uint8),np.ones((5,5),np.uint8)) > 0
    under[region] = 0
    # Use a fixed backdrop throughout the shot. A region revealed by the
    # arm should not fade with the paint of a second shoulder or hair lock.
    for name in ("explain-03", "explain-02", "explain-04", "explain-01"):
        pose = poses[name]
        visible = region & (pose.arm_alpha < 16) & (pose.canvas[..., 3] > under[..., 3])
        under[visible] = pose.canvas[visible]
    # At the left of the waist, recover the long dark lock behind the
    # sleeve; a few pale sleeve-edge pixels are outside the PSD arm mask.
    hair_area = (X>195)&(X<258)&(Y>378)&(Y<469)
    spill = hair_area & (under[...,0]>110) & (under[...,3]>32)
    for name in ("explain-03","explain-02","explain-04","explain-01"):
        pose = poses[name]
        hair = spill & (pose.arm_alpha<16) & (pose.canvas[...,0]<95) & (pose.canvas[...,3]>160)
        under[hair] = pose.canvas[hair]
        spill &= ~hair
    # Extend adjacent hair color across the few pixels where all the
    # painted poses cover the same area.
    nearby_dark = cv2.dilate(((under[...,0]<95)&(under[...,3]>160)).astype(np.uint8),
                             np.ones((11,11),np.uint8)) > 0
    residual = (spill & nearby_dark).astype(np.uint8)
    under[...,:3] = cv2.inpaint(under[...,:3].copy(),residual,4,cv2.INPAINT_TELEA)
    return under


def hand_direction(a, b, progress):
    v1, v2 = (pose.hand_tip-pose.points[-1] for pose in (a, b))
    length1, length2 = np.linalg.norm(v1), np.linalg.norm(v2)
    angle1, angle2 = np.arctan2(v1[1], v1[0]), np.arctan2(v2[1], v2[0])
    turn = (angle2-angle1+np.pi) % (2*np.pi)-np.pi
    theta = angle1+progress*turn
    return np.array([np.cos(theta), np.sin(theta)])*blend(length1, length2, progress)


def sleeve_underpaint(joints):
    shoulder,elbow,wrist = joints
    mask = np.zeros(SIZE[::-1], np.uint8)
    for a,b,width_a,width_b in ((shoulder,elbow,14,17),(elbow,wrist,17,10)):
        _,_,side = basis(b-a)
        corners = np.stack((a+side*width_a,b+side*width_b,b-side*width_b,a-side*width_a))
        cv2.fillConvexPoly(mask,np.rint(corners).astype(np.int32),255,lineType=cv2.LINE_AA)
    cv2.circle(mask,tuple(np.rint(elbow).astype(int)),16,255,-1,lineType=cv2.LINE_AA)
    layer = np.empty((*mask.shape,4), np.uint8)
    layer[...] = (215,208,229,0)
    layer[...,3] = mask
    return Image.fromarray(layer)


def interpose(a, b, backdrop, progress, directed=None):
    amount = float(smooth(progress))
    if amount <= 0:
        return Image.fromarray(a.canvas)
    if amount >= 1:
        return Image.fromarray(b.canvas)
    if a is b:
        return Image.fromarray(a.canvas)
    target = blend(a.points, b.points, amount)
    wrist = target[-1]
    upper = mix_shape(a.upper, b.upper, relative_mapping(a.points, target, 0),
                      relative_mapping(b.points, target, 0), amount)
    fore = mix_shape(a.fore, b.fore, relative_mapping(a.points, target, 1),
                     relative_mapping(b.points, target, 1), amount)
    if directed is not None:
        base,cuff,hand=directed.render(backdrop,a,b,target,amount)
        for piece in (sleeve_underpaint(target),upper,fore):
            base.alpha_composite(piece)
        if isinstance(directed,RaiseStage):
            base=close_outer_sleeve_cut(base,amount)
        for piece in (cuff,hand):
            base.alpha_composite(piece)
        return base
    # Cuff and hand share the wrist and one matte throughout the turn.
    tip = wrist+hand_direction(a, b, amount)
    hand = mix_shape(a.cuff_hand, b.cuff_hand, distal_map(a.points[-1], a.hand_tip, wrist, tip, False),
                     distal_map(b.points[-1], b.hand_tip, wrist, tip, False), amount)
    base = Image.fromarray(backdrop)
    for piece in (sleeve_underpaint(target), upper, fore, hand):
        base.alpha_composite(piece)
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("art", "parts", "work"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    guides = json.loads((args.parts/"verification.json").read_text(encoding="utf-8"))
    poses = {name: load_pose(args.art, args.parts, guides, name)
             for name in dict.fromkeys(name for _, name in KEYS)}
    backdrop = clean_backplate(poses)
    shoulder_patches = {
        ("idle","explain-01"):ShoulderPatch(poses["idle"].canvas,poses["explain-01"].canvas,raising=True),
        ("explain-04","idle"):ShoulderPatch(poses["explain-04"].canvas,poses["idle"].canvas),
    }
    pose_layers = {name:{item.name:item for item in PSDImage.open(args.parts/"psd"/f"{name}.psd")}
                   for name in ("explain-01","explain-02","explain-03","explain-04")}
    raising = prepare_raising(pose_layers["explain-01"],pose_layers["explain-02"])
    returning = prepare_return(pose_layers["explain-03"],pose_layers["explain-04"])
    directed = {("explain-01","explain-02"):raising,("explain-03","explain-04"):returning}
    landmarks = []
    for name in ("explain-02","explain-03"):
        layers = pose_layers[name]
        hand = layer_images(layers,("Hand_R",))
        sleeve = layer_images(layers,UPPER+FORE+("Cuff_R",))
        landmarks.append((hand,sleeve,poses[name].points))
    hand02,sleeve02,points02 = landmarks[0]
    hand03,sleeve03,points03 = landmarks[1]
    palm_turn = PalmTurn(hand02,hand03,sleeve02,sleeve03,points02,points03)
    args.work.mkdir(parents=True, exist_ok=True)
    # A single active cropped frame contains the arm and neighboring garment
    # and hair pixels. The underlying body has a cutout in the same area.
    base = Image.fromarray(poses["idle"].canvas)
    idle_patch = np.asarray(base.crop(PATCH))
    x0,y0,x1,y1 = PATCH
    # Keep a few pixels of matching idle artwork under the patch's feather
    # to prevent a sampling seam at its texture boundary.
    base.paste((0, 0, 0, 0), (x0+3,y0+3,x1-3,y1-3))
    base.save(args.work/"Body.png")
    manifest = []
    frames = []
    height,width = idle_patch.shape[:2]
    yy,xx = np.indices((height,width),dtype=np.float32)
    edge = np.minimum.reduce((xx,width-1-xx,yy,height-1-yy))
    patch_weight = smooth(edge/15)[..., None]
    for n in range(LAST+1):
        (start, a), (end, b) = next((left, right) for left, right in zip(KEYS, KEYS[1:])
                                    if right[0] >= n)
        progress = (n-start)/(end-start)
        if (a,b)==("explain-02","explain-03") and 0 < progress < 1:
            t=float(smooth(progress))
            target=blend(points02,points03,t)
            image=palm_turn.composite(backdrop,sleeve_underpaint(target),t)
        else:
            image=interpose(poses[a],poses[b],backdrop,progress,directed.get((a,b)))
        shoulder=shoulder_patches.get((a,b))
        if shoulder is not None and 0 < progress < 1:
            image=shoulder.apply(image,float(smooth(progress)))
        cropped = Image.fromarray(blend(idle_patch,np.asarray(image.crop(PATCH)),patch_weight).astype(np.uint8))
        name = f"Explain{n:02}"
        cropped.save(args.work/f"{name}.png")
        manifest.append((name, PATCH[0], PATCH[1], n))
        frames.append({"frame":n, "seconds":n/FPS, "between":[a,b]})
    with (args.work/"sprites.csv").open("w", newline="", encoding="ascii") as stream:
        csv.writer(stream).writerows([("Body",0,0,-1),*manifest])
    segments = [0,0]
    for n in range(1,LAST+1):
        segments.extend((2,n/FPS,n))
    motion = {
        "Version":3,
        "Meta":{"Duration":LAST/FPS,"Fps":FPS,"Loop":False,"AreBeziersRestricted":True,
                "CurveCount":1,"TotalSegmentCount":LAST,"TotalPointCount":LAST+1,"UserDataCount":0,
                "TotalUserDataSize":0,"FadeInTime":0,"FadeOutTime":0},
        "Curves":[{"Target":"Parameter","Id":"ParamNagiExplainFrame",
                   "Segments":segments}],
    }
    (args.work/"explain.motion3.json").write_text(json.dumps(motion,indent=2)+"\n")
    (args.work/"frames.json").write_text(json.dumps(frames,indent=2)+"\n")


if __name__ == "__main__":
    main()
