"""Build in-between head paintings, plus a fixed shared neck/garment source."""
import argparse
import csv
import sys
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PREVIOUS = ROOT.with_name(ROOT.name.removesuffix("14") + "13")
sys.path.insert(0, str(PREVIOUS / "source"))
from prepare_turn_art import ANGLES, BOX, CAMERA, get_art, palette, smooth, split, warp_map

X0, Y0, X1, Y1 = BOX
YY, XX = np.indices((Y1 - Y0, X1 - X0), dtype=np.float32)
BG = np.array([244, 245, 248], np.float32)
TICKS_PER_ANGLE = 4
# The six points on each original follow the same anatomy: both ear centers,
# both jaw curves, the chin tip and the point where the near jaw meets the neck.
ANATOMY = {
    -16: ((260,142),(353,145),(276,173),(321,173),(294,188),(308,190)),
    -12: ((270,144),(353,144),(282,169),(329,173),(309,185),(317,190)),
    -8: ((273,144),(365,145),(291,172),(334,174),(318,189),(325,193)),
    -4: ((271,144),(370,146),(293,173),(344,171),(317,188),(321,192)),
    0: ((274,143),(371,145),(298,174),(348,172),(323,189),(325,194)),
    4: ((276,145),(371,143),(296,170),(345,170),(323,186),(322,193)),
    8: ((274,146),(368,143),(290,170),(351,171),(328,189),(325,194)),
    12: ((284,144),(370,144),(305,172),(354,171),(347,185),(335,192)),
    16: ((289,146),(374,143),(306,171),(365,169),(348,189),(336,194)),
}


def image_out(rgba, path):
    pixels = np.uint8(np.clip(rgba, 0, 255) + .49)
    Image.fromarray(pixels).save(path, optimize=True)


def remap(pixels, dx, dy):
    return cv2.remap(pixels, XX + dx, YY + dy, cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT)


def displacement(source, target):
    points, coeff = warp_map(source, target)
    x, y = (XX + X0) / 200, (YY + Y0) / 200
    dx = coeff[-3, 0] + coeff[-2, 0] * x + coeff[-1, 0] * y
    dy = coeff[-3, 1] + coeff[-2, 1] * x + coeff[-1, 1] * y
    for center, weight in zip(points, coeff[:-3]):
        d2 = (x - center[0]) ** 2 + (y - center[1]) ** 2
        radial = d2 * np.log(np.maximum(d2, 1e-10))
        dx += weight[0] * radial
        dy += weight[1] * radial
    return dx.astype("float32"), dy.astype("float32")


def registration(angle, neutral, head, points):
    """Constrain the outer hair, then anchor both sides at the fixed costume."""
    ordered = list(points.copy())
    anatomy = ANATOMY[angle]
    ordered[9] = anatomy[4]
    ordered.extend([*anatomy[:4],anatomy[5]])
    for height in (76, 101, 126, 153, 176, 193, 205):
        edge = np.where(head[height - Y0] > .45)[0]
        if edge.size == 0:
            raise ValueError(f"Head contour missing at row {height}")
        ordered.extend([(edge[0] + X0, height), (edge[-1] + X0, height)])
    # The lower hair meets a common neck and shoulder assembly across the turn.
    # Add positional anchors that are shared by every adjacent pair.
    ordered.extend([(247, 210), (278, 212), (307, 211), (336, 211),
                    (361, 212), (388, 211)])
    if neutral is not None:
        reference = neutral[0]
        ordered[-8:-6] = [tuple(reference[-8]), tuple(reference[-7])]
    return np.asarray(ordered)


def layers():
    data = {}
    neutral = None
    for a, art, points in sorted(get_art(), key=lambda item: (item[0] != 0, item[0])):
        _, clean, head, hair, fringe = split(art, points, a)
        sl = np.s_[Y0:Y1, X0:X1]
        clean, head, hair, fringe = (arr[sl] for arr in (clean, head, hair, fringe))
        rgb = art[sl]
        skin, blue = palette(rgb)
        # Do not carry drawn collar or shirt pixels into the yaw sprites.
        # A small soft edge stays only around actual skin and hair pigment.
        flesh = cv2.morphologyEx(skin.astype("uint8"), cv2.MORPH_CLOSE, np.ones((5,5),np.uint8))
        hair_fill = cv2.morphologyEx((hair > .45).astype("uint8"), cv2.MORPH_CLOSE, np.ones((5,5),np.uint8))
        material = cv2.GaussianBlur(np.maximum(flesh, hair_fill).astype("float32"), (3, 3), .55)
        lower = smooth((YY + Y0 - 182) / 16)
        ink_only = 1 - lower * (1 - material)
        neck_fade = smooth((213 - YY - Y0) / 15)
        hair_fade = smooth((220 - YY - Y0) / 19)
        hair_region = cv2.GaussianBlur(hair_fill.astype("float32"), (3,3), .55)
        fade = neck_fade * (1 - hair_region) + hair_fade * hair_region
        a_head = head * ink_only * fade
        # Replica of the foreground fringe on a separate draw order for eyelids.
        a_fringe = a_head * fringe
        pack = np.dstack((clean * a_head[..., None], a_head,
                          rgb * a_fringe[..., None], a_fringe)).astype("float32")
        marks = registration(a, neutral, head, points)
        data[a] = marks, pack
        if a == 0:
            neutral = data[a]
    return data


def grey(pixels):
    alpha = pixels[..., 3:4]
    rgb = pixels[..., :3] + BG * (1 - alpha)
    return cv2.cvtColor(rgb.astype("uint8"), cv2.COLOR_RGB2GRAY)


def compute_flow(left, right):
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(0)
    flow = dis.calc(grey(left), grey(right), None)
    # Suppress unconstrained motion on the blank background.
    active = cv2.dilate(np.maximum(left[..., 3], right[..., 3]), np.ones((9,9),np.uint8))
    capped = np.clip(flow, -20, 20)
    return cv2.GaussianBlur(capped, (5,5), .9) * active[...,None]


def shift_frame(pixels, flow, proportion):
    # Invert x + tF(x) with successive samples of the same displacement.
    dx = -proportion * flow[..., 0]
    dy = -proportion * flow[..., 1]
    for _ in range(3):
        sample = remap(flow, dx, dy)
        dx = -proportion * sample[..., 0]
        dy = -proportion * sample[..., 1]
    return remap(pixels, dx, dy)


def straight(premult, alpha):
    return premult / np.maximum(alpha[..., None], 1e-5)


def hair_detail(a, b, aa, ba, color, t):
    """Use one aligned original for fine hair linework at each angle."""
    left,right=(straight(a,aa),straight(b,ba))
    left_hair=smooth((155-left[...,0])/38)*smooth((left[...,2]-left[...,0]-4)/10)
    right_hair=smooth((155-right[...,0])/38)*smooth((right[...,2]-right[...,0]-4)/10)
    common=left_hair*right_hair*smooth((np.minimum(aa,ba)-.65)/.28)
    width=1.32
    paint_t=float(smooth((t-.25)/.5))
    paint_a=cv2.GaussianBlur(left,(0,0),width)
    paint_b=cv2.GaussianBlur(right,(0,0),width)
    if t<.5:
        selected=left-paint_a
    else:
        selected=right-paint_b
    weight=.72+.28*float(smooth(abs(t-.5)/.12))
    hair=(1-paint_t)*paint_a+paint_t*paint_b+weight*selected
    return color+(hair-color)*common[...,None]


def clean_below_ear(rgb, anatomy, t, angle):
    """Remove the leftover warm echo of an ear below the true jaw contour."""
    left_side=angle>0
    ear=anatomy[14 if left_side else 15]
    jaw=anatomy[16 if left_side else 17]
    chin=anatomy[9]
    y=YY+Y0
    sign=1 if left_side else -1
    jaw_x=np.interp(y,[ear[1]+9,jaw[1],chin[1]],
                    [ear[0]+sign*2,jaw[0],chin[0]])
    distance=(jaw_x-XX-X0)*sign
    band=smooth((distance-2)/5)*smooth((22-distance)/8)
    height=smooth((y-ear[1]-10)/8)*smooth((chin[1]+2-y)/8)
    r,g,b=rgb.transpose(2,0,1)
    warm=smooth((r-102)/57)*smooth((r-b-1)/23)
    # Sample the adjacent dark lock at the same height, keeping its shading.
    sample=remap(rgb,np.full_like(XX,-sign*9),np.zeros_like(YY))
    sample_dark=smooth((148-sample[...,0])/53)
    weight=band*height*warm*sample_dark*min(1.,4*t*(1-t))*smooth((abs(angle)-3)/4)
    return rgb+(sample-rgb)*weight[...,None]


def merge(a, b, t, anatomy=None, angle=0):
    """Blend aligned pigments, with one continuous silhouette per output frame."""
    out = []
    for idx in (0, 4):
        a_alpha, b_alpha = a[..., idx+3], b[..., idx+3]
        coverage = a_alpha*(1-t) + b_alpha*t
        color = straight(a[..., idx:idx+3]*(1-t) + b[..., idx:idx+3]*t, coverage)
        if anatomy is not None:
            color=hair_detail(a[...,idx:idx+3],b[...,idx:idx+3],a_alpha,b_alpha,color,t)
        if idx == 0:
            # Keep the interpolated contour crisp. This also suppresses the
            # translucent double edge from two slightly different mattes.
            base = smooth((coverage-.12)/.76)
            lower = smooth((YY + Y0 - 189)/14)
            alpha = base*(1-lower) + coverage*lower
            if anatomy is not None:
                # Reject a second faint jaw shadow where only one source carries
                # warm shading. The already-aligned dark jaw and hair contours
                # are protected by comparing only two warm skin samples.
                mx,my=anatomy[9]
                jaw=np.exp(-((XX+X0-mx)/35)**2-((YY+Y0-my+4)/23)**2)
                colors=[straight(a[...,:3],a_alpha),straight(b[...,:3],b_alpha)]
                luminous=[rgb.mean(axis=2) for rgb in colors]
                skin=[]
                for rgb in colors:
                    rr,gg,bb=rgb.transpose(2,0,1)
                    skin.append(smooth((rr-141)/32)*smooth((rr-bb-13)/12))
                lighter=np.where((luminous[0]>luminous[1])[...,None],colors[0],colors[1])
                mismatch=smooth((np.abs(luminous[0]-luminous[1])-8)/28)
                correction=jaw*skin[0]*skin[1]*mismatch*min(1,4*t*(1-t))*.51
                color=color*(1-correction[...,None])+lighter*correction[...,None]
                visible=(coverage>.96).astype("float32")
                high=color-cv2.GaussianBlur(color,(0,0),.72)
                color=np.clip(color+high*(.32*visible*(1-lower))[...,None],0,255)
                color=clean_below_ear(color,anatomy,t,angle)
        else:
            alpha = coverage
        out.append(np.dstack((color, alpha*255)))
    return out


def key_images(work):
    data = layers()
    output = {}
    for angle in ANGLES[:-1]:
        left, l_image = data[angle]
        right, r_image = data[angle+4]
        mid = (left+right)*.5
        l_mid = remap(l_image,*displacement(mid,left))
        r_mid = remap(r_image,*displacement(mid,right))
        ab = compute_flow(l_mid, r_mid)
        ba = compute_flow(r_mid, l_mid)
        for step in range(4*TICKS_PER_ANGLE+1):
            k = angle*TICKS_PER_ANGLE+step
            if k in output:
                continue
            t = step / (4*TICKS_PER_ANGLE)
            if step in (0, 4*TICKS_PER_ANGLE):
                chosen = l_image if step == 0 else r_image
                images = merge(chosen, chosen, .5)
            else:
                target = (1-t)*left+t*right
                offsets = displacement(target,mid)
                moving_left = remap(shift_frame(l_mid,ab,t),*offsets)
                moving_right = remap(shift_frame(r_mid,ba,1-t),*offsets)
                images = merge(moving_left, moving_right, t, target, k/TICKS_PER_ANGLE)
            identifier = f"{k+16*TICKS_PER_ANGLE:03}"
            for name, image in zip(("Head","Fringe"), images):
                image_out(image,work/f"Turn{name}{identifier}.png")
            output[k] = identifier
    with (work/"turn-plates.csv").open("w",newline="",encoding="ascii") as f:
        csv.writer(f).writerows((identifier,k/TICKS_PER_ANGLE) for k,identifier in output.items())


def common_body(work, old):
    sprite_row = next(line.split(",") for line in (old/"sprites.csv").read_text().splitlines()
                      if line.startswith("Body0000,"))
    with Image.open(old/"Body0000.png") as image:
        rgb_a = np.asarray(image.convert("RGBA")).copy()
    y, x = np.indices(rgb_a.shape[:2], dtype=np.float32)
    y = (y + int(sprite_row[2])) * CAMERA
    x = (x + int(sprite_row[1])) * CAMERA + 20
    skin, hair = palette(rgb_a[:,:,:3])
    pigment = cv2.GaussianBlur(np.maximum(skin,hair).astype("float32"), (5,5), .8)
    # Keep only the common neck and shoulder material. In the skin area the
    # join lies below the jaw and before the collar V. Hair takes the longer
    # path to meet the fixed locks at the shoulder.
    lower = np.where(abs(x-323)<33, 192, 197)
    common = smooth((y-lower)/15)
    fabric = smooth((y-191)/11)
    matte = common*pigment + fabric*(1-pigment)
    rgb_a[...,3] = np.rint(rgb_a[...,3]*matte).astype("uint8")
    image_out(rgb_a, work/"Body0000.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v13_work", type=Path)
    parser.add_argument("v12_work", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    work = args.output
    work.mkdir(parents=True, exist_ok=True)
    for f in args.v13_work.glob("*.png"):
        if not f.name.startswith(("Turn", "texture_")):
            copyfile(f, work/f.name)
    for name in ("sprites","placements","art-face-keys","ear-keys","head-landmarks",
                 "head-warp","uniform-keys","turn-features"):
        copyfile(args.v13_work/(name+".csv"), work/(name+".csv"))
    common_body(work,args.v12_work)
    key_images(work)


if __name__ == "__main__":
    main()
