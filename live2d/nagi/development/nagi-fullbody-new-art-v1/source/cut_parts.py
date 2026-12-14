"""Cut registered Nagi artwork into layered PSDs and Cubism input sprites."""
import argparse
import json
import struct
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

from register_art import ART, INPUT, ROOT, SIZE

W, H = SIZE
Y, X = np.indices((H, W), dtype=np.float32)
FAMILIES = ("wave", "explain", "bow", "shift")
# A painted idle copy terminates each gesture. The return motion then resets
# the pose selector while both visible artwork and deformation match idle.
NAMES = ["idle"] + [name for family in FAMILIES for name in
                    [*(f"{family}-{i:02}" for i in range(1, 5)), "idle"]]
ORDERS = {"BackHair": 200, "Base": 300, "UpperSleeveR": 350, "UpperSleeveL": 351,
          "ForeSleeveR": 355, "ForeSleeveL": 356, "CuffR": 360, "CuffL": 361,
          "HandR": 365, "HandL": 366, "Collar": 370, "Face": 375, "FrontHair": 390}


def load_inputs():
    alignment = json.loads((ART / "registration-result.json").read_text())
    guides = json.loads((INPUT / "joint-guides.json").read_text())
    data = {}
    for name in set(NAMES):
        if name == "idle":
            coordinates, transform = guides["idle"], alignment["idle"]
        else:
            group, n = name.split("-")
            coordinates, transform = guides[group][int(n)-1], alignment["poses"][name]
        coords = np.asarray(coordinates, dtype=np.float32) * transform["scale"] + transform["offset"]
        data[name] = (np.array(Image.open(ART / f"{name}.png")), dict(zip(guides["labels"], coords)))
    return data


def axes(a, b):
    direction = b - a
    length = max(1, np.linalg.norm(direction))
    unit = direction / length
    side = np.array([-unit[1], unit[0]])
    dx, dy = X - a[0], Y - a[1]
    along = (dx * unit[0] + dy * unit[1]) / length
    cross = dx * side[0] + dy * side[1]
    distance = np.hypot((along - np.clip(along, 0, 1)) * length, cross)
    return along, cross, distance, unit, side


def face_features(image, points):
    sprites = []
    skin = image[..., :3].astype(np.int16)
    r, g, b = skin.transpose(2, 0, 1)
    hue = (r > 218) & (g > 154) & (r - b > 18) & (g - b > 7)
    region = np.zeros(image.shape[:2], np.uint8)
    def create_feature(kind, center, dims, radial, draw_line):
        w, h = dims
        x, y = np.rint(center - [w/2, h/2]).astype(int)
        source = image[y:y+h, x:x+w].copy()
        eye = kind.startswith("Eye")
        lip = kind == "Mouth"
        gy, gx = np.indices((h, w), dtype=np.float32)
        u, v = (gx-(w-1)/2)/(w/2), (gy-(h-1)/2)/(h/2)
        ink_mask = np.clip((1-(u/radial[0])**2-(v/radial[1])**2)*4, 0, 1)
        hue_roi = hue[y:y+h, x:x+w]
        swatch = source[..., :3][hue_roi]
        color = np.median(swatch, axis=0) if len(swatch) else (248, 201, 180)
        # Avoid overpainting a contiguous dark bang on the edge of an eye.
        if eye:
            core = (np.abs(v) < .56) & (np.abs(u) < .72)
            guard = (source[..., 0] > 78) | core
            ink_mask *= guard
        if eye or lip:
            cleaned = source.copy()
            cleaned[..., :3] = np.rint(source[..., :3]*(1-ink_mask[..., None]) +
                                       color*ink_mask[..., None])
            canvas = Image.fromarray(cleaned)
            draw_line(ImageDraw.Draw(canvas), w, h)
            output = np.array(canvas)
            edge = np.clip((1 - np.maximum(abs(u), abs(v))) * 5, 0, 1)
            output[..., 3] = (edge * source[..., 3]).astype(np.uint8)
            sprites.append((kind, x, y, output))
            if eye:
                # At half open, retain the original pupil and sclera below
                # the descending lid. Cover the top of the eye with skin.
                closing_line = h*(.56 + .085*(1-u*u))
                partial = ink_mask * np.clip((closing_line - gy + .6)/1.5, 0, 1)
                half = source.copy()
                half[..., :3] = np.rint(source[..., :3]*(1-partial[..., None]) +
                                         color*partial[..., None])
                canvas = Image.fromarray(half)
                lid_points = [(i,round(float(closing_line[0,i]))) for i in range(5,w-5)]
                ImageDraw.Draw(canvas).line(lid_points,fill=(51,34,40,255),width=2,joint="curve")
                half = np.array(canvas)
                half[..., 3] = (edge * source[..., 3]).astype(np.uint8)
                sprites.append((kind+"Half", x, y, half))
            region[y:y+h, x:x+w] = np.maximum(region[y:y+h, x:x+w],
                                              (ink_mask*255).astype(np.uint8))
        else:
            axis = gx if kind.endswith("X") or kind == "MouthForm" else gy
            weight = np.maximum(0, (1-u*u)*(1-v*v))
            for suffix, sign in (("Low", -1), ("High", 1)):
                offset = sign * 3.2 * weight
                warped = cv2.remap(source, gx+offset if axis is gx else gx,
                                   gy+offset if axis is gy else gy, cv2.INTER_LINEAR)
                envelope = np.clip((1-np.maximum(abs(u), abs(v)))*5, 0, 1)
                if kind == "MouthForm":
                    clean = source.copy()
                    clean[..., :3] = np.rint(source[..., :3]*(1-ink_mask[..., None]) +
                                            color*ink_mask[..., None])
                    temp = Image.fromarray(clean)
                    lip = [(round(w*(.19 + .62*t/12)),
                            round(h*(.49 + sign*.15*np.sin(np.pi*t/12)))) for t in range(13)]
                    ImageDraw.Draw(temp).line(lip,fill=(101,58,55,255),width=1)
                    warped = np.array(temp)
                warped[..., 3] = (envelope*source[..., 3]).astype(np.uint8)
                sprites.append((kind + suffix, x, y, warped))
    def lid(draw, w, h):
        arc = [(round(w*(.17 + .66*t/12)), round(h*(.50+.14*np.sin(np.pi*t/12)))) for t in range(13)]
        draw.line(arc, fill=(49, 33, 40, 255), width=2, joint="curve")
    def open_lip(draw, w, h):
        draw.ellipse((w*.24, h*.21, w*.76, h*.79), fill=(104, 47, 53, 255))
        draw.ellipse((w*.35, h*.56, w*.65, h*.73), fill=(199, 101, 109, 255))
    for side in "RL":
        eye = points[f"Eye{side}"]
        create_feature(f"Eye{side}", eye, (36, 19), (.90, .93), lid)
        create_feature(f"Brow{side}", eye + [0, -12], (33, 15), (1, 1), None)
    eye_center = (points["EyeR"] + points["EyeL"]) / 2
    for axis in ("X", "Y"):
        create_feature("Gaze" + axis, eye_center, (82, 17), (1, 1), None)
    create_feature("Mouth", points["Mouth"], (26, 20), (.90, .88), open_lip)
    create_feature("MouthForm", points["Mouth"], (30, 15), (1, 1), None)
    return sprites, region


def split_art(image, p):
    rgba = np.asarray(image)
    r, g, b, opacity = rgba.astype(np.int16).transpose(2, 0, 1)
    skin = (r > g + 14) & (g > b + 6) & (r > 120)
    dark = (b > r + 2) & (r < 122)
    sleeves = np.zeros((H, W), dtype=bool)
    parts = {}
    cx = (p["EyeL"][0] + p["EyeR"][0]) / 2
    for side in "RL":
        s, e, c, w = (p[f"{joint}{side}"] for joint in ("Shoulder", "Elbow", "Cuff", "Wrist"))
        u, _, u_dist, _, _ = axes(s, e)
        f, _, f_dist, _, _ = axes(e, w)
        h, _, h_dist, _, _ = axes(c, w)
        outward = X < cx-40 if side == "R" else X > cx+40
        upper = (u_dist < 30) & (u > -.12) & (u < 1.05)
        lower = (f_dist < 37) & (f > -.10) & (f < 1.05)
        selector = outward & (opacity > 0) & (~dark) & (~sleeves)
        hand = selector & skin & (h > .62) & (h_dist < 55) & (Y > p["EyeR"][1]+18)
        cuff = selector & (~hand) & (h >= -.6) & (h <= 1.08) & (h_dist < 23)
        fore = selector & lower & (~(hand | cuff)) & ((f_dist < u_dist) | (u >= 1))
        upper = selector & upper & (~(hand | cuff | fore)) & (~skin)
        parts[f"UpperSleeve{side}"] = upper
        parts[f"ForeSleeve{side}"] = fore
        parts[f"Cuff{side}"] = cuff
        parts[f"Hand{side}"] = hand
        sleeves |= upper | fore | cuff | hand
    head_top = Y < p["Mouth"][1] + 31
    torso = ~sleeves & (opacity > 0)
    front_hair = torso & dark & head_top
    left_fringe = (X < cx-34) & (X > cx-62)
    right_fringe = (X > cx+34) & (X < cx+62)
    front_hair |= torso & dark & (left_fringe | right_fringe) & (Y < p["Hips"][1]-45)
    face = torso & head_top & ~front_hair & (abs(X-cx) < 61)
    back_hair = torso & dark & ~front_hair & ~face & (Y < p["Hips"][1]+18)
    collar = torso & ~front_hair & ~face & ~back_hair & (abs(X-cx)<49)
    collar &= (Y > p["Mouth"][1]+25) & (Y < p["Mouth"][1]+87)
    parts |= {"Face": face, "FrontHair": front_hair, "BackHair": back_hair, "Collar": collar,
              "Base": torso & ~(front_hair | face | back_hair | collar)}
    if not np.array_equal(sum(mask.astype(np.uint8) for mask in parts.values()), opacity > 0):
        raise ValueError("Parts must cover the original artwork exactly once")
    return parts


def crop_part(source, mask):
    layer = source.copy()
    layer[~mask] = 0
    image = Image.fromarray(layer)
    box = image.getbbox()
    return (image.crop(box), *box[:2]) if box else None


def write_psd(path, image, parts, features, p):
    psd = PSDImage.new("RGBA", SIZE)
    for label, mask in sorted(parts.items(), key=lambda item: ORDERS[item[0]]):
        item = crop_part(image, mask)
        if item:
            art, x, y = item
            PixelLayer.frompil(art, parent=psd, name=label, left=x, top=y)
    diagnostic = np.zeros((H, W, 4), dtype=np.uint8)
    for side in "RL":
        for joint in ("Shoulder", "Elbow", "Wrist"):
            x, y = np.rint(p[joint+side]).astype(int)
            sample = image[max(0,y-5):y+6, max(0,x-5):x+6, :3]
            color = np.median(sample.reshape(-1, 3), axis=0).astype(np.uint8)
            under = Image.fromarray(diagnostic)
            ImageDraw.Draw(under).ellipse((x-12, y-12, x+12, y+12), fill=tuple(color)+(255,))
            diagnostic = np.array(under)
    art, x, y = crop_part(diagnostic, diagnostic[..., 3]>0)
    layer = PixelLayer.frompil(art, parent=psd, name="Joint underpaint guide", left=x, top=y)
    layer.visible = False
    center = (p["EyeR"][0]+p["EyeL"][0])/2
    chest = (Y > p["Mouth"][1]+34) & (Y < p["Hips"][1]-21) & (abs(X-center)<66)
    cover = (parts["FrontHair"] | parts["BackHair"]) & chest
    if cover.any():
        replacement = cv2.inpaint(image[...,:3],cover.astype(np.uint8),8,cv2.INPAINT_TELEA)
        sample = image[...,:3][chest & ~cover & (image[...,0]>180) & (image[...,3]>200)]
        if len(sample):
            replacement[cover] = (.64*np.median(sample,axis=0)+.36*replacement[cover]).astype(np.uint8)
        underpaint = np.dstack((replacement,cover.astype(np.uint8)*255))
        patch, x, y = crop_part(underpaint,cover)
        layer = PixelLayer.frompil(patch,parent=psd,name="Blouse under the hair",left=x,top=y)
        layer.visible = False
    for name, x, y, rgba in features:
        if name not in {"EyeR", "EyeL", "EyeRHalf", "EyeLHalf", "Mouth"}:
            continue
        layer = PixelLayer.frompil(Image.fromarray(rgba), parent=psd, name=name, left=x, top=y)
        layer.visible = False
    psd.save(path)
    loaded = PSDImage.open(path)
    if len(loaded) < 10 or loaded.size != SIZE:
        raise ValueError(f"PSD verification failed: {path.name}")


def flow_for(a, b, src_joints, dst_joints, moving_arm):
    size = (W//2, H//2)
    def gray(rgba):
        image = rgba[..., :3] * (rgba[..., 3:4]/255) + 238*(1-rgba[..., 3:4]/255)
        return cv2.resize(cv2.cvtColor(image.astype(np.uint8), cv2.COLOR_RGB2GRAY), size)
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    flow.setFinestScale(1)
    result = flow.calc(gray(a), gray(b), None)
    result = cv2.resize(result, SIZE)*2
    if moving_arm:
        nearest = np.full((H,W), np.inf, np.float32)
        rig = np.zeros_like(result)
        for segment in (("ShoulderR", "ElbowR"), ("ElbowR", "WristR")):
            a, b = (src_joints[x] for x in segment)
            c, d = (dst_joints[x] for x in segment)
            progress, cross, distance, unit, side = axes(a, b)
            target = d-c
            target_unit = target/max(1, np.linalg.norm(target))
            target_side = np.array([-target_unit[1], target_unit[0]])
            samples = c + progress[..., None]*target + cross[..., None]*target_side
            rig = np.where((distance < nearest)[..., None], samples - np.stack((X,Y), axis=-1), rig)
            nearest = np.minimum(nearest, distance)
        influence = np.clip((51-nearest)/26, 0, 1)
        influence *= np.clip((src_joints["Mouth"][0]-X-26)/30, 0, 1)
        sx, sy = src_joints["ShoulderR"]
        influence *= np.clip((np.hypot(X-sx,Y-sy)-8)/44,0,1)
        result = result*(1-influence[...,None]) + rig*influence[..., None]
    result[Y >= 921] = 0
    result *= np.minimum(1, np.clip((950-Y)/50, 0, 1))[..., None]
    return cv2.GaussianBlur(result,(11,11),0)


def build(output):
    output.mkdir(parents=True,exist_ok=True)
    psd_dir = ROOT/"parts"
    psd_dir.mkdir(exist_ok=True)
    data = load_inputs()
    split = {}
    for name, (image,p) in data.items():
        masks = split_art(image,p)
        features, _ = face_features(image,p)
        write_psd(psd_dir / f"{name}.psd", image, masks, features, p)
        kernel = np.ones((9,9), np.uint8)
        split[name] = [item for label, mask in masks.items()
                       if (part := crop_part(image,cv2.dilate(mask.astype(np.uint8),kernel)>0))
                       for item in [(label,part[1],part[2],part[0])]]
        split[name] += [(label,x,y,Image.fromarray(rgba)) for label,x,y,rgba in features]
    joint_records = {name: {p: [round(float(c),2) for c in xy] for p,xy in points.items()}
                     for name,(_,points) in sorted(data.items())}
    (ROOT/"art"/"registered-joints.json").write_text(json.dumps(joint_records,indent=2)+"\n")
    rows = []
    for i,name in enumerate(NAMES):
        for label, x, y, image in split[name]:
            sprite = f"Art{i:02}{label}"
            image.save(output/(sprite+".png"))
            drawable = f"Layer{ORDERS[label]}" if label in ORDERS else label
            rows.append(f"{i}\t{sprite}\t{drawable}\t{x}\t{y}\n")
        # At duplicate idle boundaries, connect only within the current motion.
        if i:
            for neighbor, suffix in ((i-1,"L"), (i+1,"R")):
                if neighbor < 0 or neighbor >= len(NAMES):
                    continue
                adjacent = NAMES[neighbor]
                if name == adjacent:
                    continue
                a, aa = data[name]
                b, bb = data[adjacent]
                field = flow_for(a,b,aa,bb,any(n.startswith(("wave","explain")) for n in (name,adjacent)))
                (output/f"flow{i:02}{suffix}.bin").write_bytes(struct.pack(">ii",W,H)+field.astype(">f4").tobytes())
    (output/"sprites.tsv").write_text("".join(rows),encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
