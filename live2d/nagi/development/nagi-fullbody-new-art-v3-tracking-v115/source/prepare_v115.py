"""Register 41 independent drawings and transfer local shape/color corrections into v115."""
import argparse
import csv
import json
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v113/source"))
from prepare_v113 import (BG, SIZE, adjust_sprite, exact_replace, landmarks, mask_image,
                          register, rgb, transfer, write_json)

PREFIXES = {"wave": "WaveJoined", "explain": "ExplainJoined", "bow": "BowJoined"}
ARM = {"sleeve": (77, 175, 307, 440), "hand": (65, 148, 225, 496),
       "sleeve-hair": (163, 180, 318, 466)}
BOW = {"sleeve-left": (163, 184, 302, 464), "sleeve-right": (347, 185, 474, 464),
       "hair": (174, 130, 470, 469), "collar": (255, 172, 399, 326)}
TURN = {"fringe": (221, 47, 420, 145), "rear-hair": (204, 59, 442, 218),
        "cheek-ear": (239, 94, 405, 193)}
# These small windows describe the individual source components. Feature metrics
# use only their outlines, above the neck and away from the body patches.
FACE = {"brows": (251, 92, 389, 128), "eye-left": (248, 111, 320, 153),
        "eye-right": (319, 111, 394, 153), "mouth": (281, 146, 363, 184)}
KINDS = {"hand": "skin", "cheek-ear": "skin", "sleeve": "cloth",
         "sleeve-left": "cloth", "sleeve-right": "cloth", "collar": "cloth",
         "fringe": "hair", "rear-hair": "hair", "hair": "hair"}
GROUPS = ("02-03", "03-09", "face")


def ease(t):
    t = float(np.clip(t, 0, 1))
    return t*t*t*(10+t*(-15+6*t))


def save_rgb(path, pixels):
    Image.fromarray(pixels).save(path, optimize=True)


def cuts(dest, art, alpha, boxes):
    dest.mkdir(parents=True, exist_ok=True)
    support = np.zeros_like(alpha)
    specs = {}
    for label, (l,t,r,b) in boxes.items():
        pixels = art[t:b,l:r]
        red,green,blue = pixels.astype(np.int16).transpose(2,0,1)
        skin = (red-green > 15) & (red-blue > 20)
        hair = (blue-red > 3) & (green < 155) & ~skin
        cloth = ((red > 108) & (blue > green-11) & ~skin) | ((green-red > 12) & (blue-red > 14))
        ink = (green < 150) & ~skin
        kind = KINDS.get(label, "mixed" if label == "sleeve-hair" else "ink")
        selected = {"skin":skin, "hair":hair, "cloth":cloth, "ink":ink, "mixed":hair|cloth}[kind]
        opacity = alpha[t:b,l:r]*selected
        save_rgb(dest/f"{label}.png", np.dstack((pixels, np.uint8(opacity*255+.5))))
        support[t:b,l:r] = np.maximum(support[t:b,l:r], opacity)
        specs[label] = {"box":[l,t,r,b], "solid_px":int(np.count_nonzero(opacity>.55))}
    return support,specs


def skin_landmarks(art, crown):
    """Use the center of the widest row of facial skin for a head-height proxy."""
    r,g,b=art.astype(np.int16).transpose(2,0,1)
    start, end = crown+23, crown+120
    skin = (r[start:end,248:393]-g[start:end,248:393]>15) & (r[start:end,248:393]-b[start:end,248:393]>20)
    sizes = skin.sum(axis=1)
    good = np.flatnonzero(sizes >= .78*max(sizes.max(), 1))
    return None if not len(good) else round(float(np.median(good))+23,1)


def overlay(a, b):
    ma,mb = [mask_image(x)[1] for x in (a,b)]
    out = ((a.astype(np.float32)+b)*.5).astype(np.uint8)
    for m,color in ((ma,(31,158,171)),(mb,(222,82,129))):
        edge = m ^ cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        out[edge] = color
    return out


def make_sheets(dest, groups, boards, label):
    font = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 19)
    for group in GROUPS:
        seq = groups[group]
        cols = 6
        panel = Image.new("RGB",(cols*196, 48+330*((len(seq)+cols-1)//cols)), "#eff2f7")
        draw = ImageDraw.Draw(panel)
        draw.text((9,10),label,fill="#142637",font=font)
        for i,f in enumerate(seq):
            x,y=196*(i%cols),48+330*(i//cols)
            tile=Image.fromarray(boards[f]).crop((62,22,580,946))
            tile.thumbnail((190,301), Image.Resampling.LANCZOS)
            panel.paste(tile,(x+(196-tile.width)//2,y+25))
            draw.text((x+10,y),f"{f/30:.3f}秒  F{f:03}",fill="#142637",font=font)
        panel.save(dest/f"{group}.jpg",quality=91,optimize=True)


def feature_boxes(crown_delta, yaw):
    dx=round(yaw*.95)
    dy=round(crown_delta*.72)
    return {label:(l+dx,t+dy,r+dx,b+dy) for label,(l,t,r,b) in FACE.items()}


def common_canvas(raw_art, idle, baseline, motion):
    # Source aspect and leg stance are retained. Crown compression in the
    # bow is taken from the actual frame, so a bowed drawing stays bowed.
    return register(raw_art, idle, baseline, motion)


def add(pending, name, x, y, delta, weight):
    if weight >= .009:
        pending.setdefault((name,x,y), []).append((*delta,weight))
        return 1
    return 0


def prepare(base, work, out):
    cv2.setNumThreads(3)
    raw = np.memmap(base/"compare/continuity-v114.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    work.mkdir(parents=True,exist_ok=True)
    for path in base.iterdir():
        if path.suffix in (".png",".csv",".java") and not path.name.startswith("texture_"):
            copyfile(path,work/path.name)
    artdir = DEV/"nagi-fullbody-new-art-v3-v114-intermediate-art-v1"
    manifest = json.loads((artdir/"artwork.json").read_text(encoding="utf-8"))
    sprites = list(csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()))
    angles = list(csv.reader((base/"turn-plates.csv").read_text(encoding="utf-8").splitlines()))
    idle_marks = landmarks(mask_image(raw[0])[1])
    idle_art,_,idle_fit = common_canvas(rgb(DEV/"nagi-fullbody-new-art-v3/art/idle.png"),
                                          idle_marks,raw[0],"idle")
    idle = idle_fit["registered_anchors"]
    fit = out/"art-fit"
    for sub in ("registered","idle-overlay"):
        (fit/sub).mkdir(parents=True,exist_ok=True)
    save_rgb(fit/"idle-registered.png",idle_art)
    save_rgb(work/"idle-reference.png",idle_art)
    boards,records,pending = {},[],{}
    for entry in manifest["artwork"]:
        f, motion, yaw = entry["frame"], entry["motion"], entry["yaw"]
        ident = f"f{f:03}"
        art,alpha,info = common_canvas(rgb(artdir/entry["file"]),idle_marks,raw[f],motion)
        save_rgb(fit/"registered"/f"{ident}.png",art)
        board = overlay(idle_art,art)
        cv2.line(board,(35,idle["bottom"]),(603,idle["bottom"]),(31,158,171),1)
        save_rgb(fit/"idle-overlay"/f"{ident}.png",board)
        boards[f] = board
        info.update(frame=f, seconds=f/30, motion=motion, yaw=yaw,
                    head_proxy_px=skin_landmarks(art,info["registered_anchors"]["top"]))
        info["sole_delta_px"] = [info["registered_anchors"]["feet"][i]["y"]-idle["feet"][i]["y"] for i in range(2)]
        info["foot_x_delta_px"] = [round(info["registered_anchors"]["feet"][i]["x"]-idle["feet"][i]["x"],2) for i in range(2)]
        outparts = fit/"parts"/ident
        _,feature = cuts(outparts,art,alpha,feature_boxes(info["crown_delta_px"],yaw))
        info["parts"] = feature
        active = 0
        if motion in PREFIXES and entry["selector"] > 0:
            boxes = BOW if motion == "bow" else ARM
            support,parts = cuts(outparts,art,alpha,boxes)
            info["parts"].update(parts)
            delta = transfer(raw[f],art,support,boxes.values())
            center = entry["selector"]
            # Preserve the shared idle and taper through 0.27–0.37 seconds.
            for name,x,y,order,*ids in sprites:
                if order!="100" or len(ids)!=1 or not name.startswith(PREFIXES[motion]):
                    continue
                offset = abs(int(ids[0])-center)
                weight = .86*ease(1-offset/10)
                active += add(pending,name,int(x),int(y),delta,weight)
        if entry["group"] == "face":
            support,parts = cuts(outparts,art,alpha,TURN)
            info["parts"].update(parts)
            # Keep eyes and mouth on their separate tracking meshes.
            support[100:190,250:391] = 0
            flow,shade = transfer(raw[f],art,support,TURN.values())
            flow[103:182,259:383] = 0
            shade[103:182,259:383] = 0
            for i,angle in angles:
                angle=float(angle)
                weight = .65*ease(1-abs(angle-yaw)/4.8)*ease(abs(angle)/4)
                for layer in ("TurnHead","TurnFringe"):
                    active += add(pending,layer+i,(207-20)/.9375,39/.9375,(flow,shade),weight)
        info["texture_targets"] = active
        records.append(info)
    for (name,x,y),changes in pending.items():
        factor=max(1,sum(c[2] for c in changes))
        flow=sum(c[0]*(c[2]/factor) for c in changes)
        shade=sum(c[1]*(c[2]/factor) for c in changes)
        adjust_sprite(work/f"{name}.png",x,y,flow,shade,1,False)
    make_sheets(fit/"idle-overlay",manifest["groups"],boards,"待機原画と途中原画　青＝待機　桃＝途中")
    java=work/"TrackingModel.java"
    text=java.read_text(encoding="utf-8").replace("tracking-v114","tracking-v115").replace("追従 v114","追従 v115")
    # F132/F180: carry the skin crease into the closed shape without moving
    # the opposite eye. F235/F242/F248: preserve upper-lip placement and
    # round out only the lower curve on partly open mouth keys.
    text=exact_replace(text,"(4.15f+1.45f*curved)*(1-fade(openNow/.15f))",
                       "(4.05f+1.65f*curved)*(1-fade(openNow/.15f))")
    text=exact_replace(text,".11f+.94f*openness+.20f*fade((openness-.55f)/.45f)",
                       ".11f+.94f*openness+.20f*fade((openness-.55f)/.45f)+.06f*curvedMouth(openness)")
    text=exact_replace(text,"    static float roundMouth(float open,float surprise){",
                       "    static float curvedMouth(float open){\n        return fade(open/.32f)*fade((1-open)/.52f);\n    }\n\n    static float roundMouth(float open,float surprise){")
    # Present artwork F123–150 with a slightly rounded lower lid when
    # the surprise key contributes. Both upper stroke and sclera share it.
    text=text.replace("(ink<0?.62f:.39f)*surprise","(ink<0?.62f:.43f)*surprise")
    text=text.replace("(y<0?.62f:.39f)*v.get(3)","(y<0?.62f:.43f)*v.get(3)")
    java.write_text(text,encoding="utf-8")
    write_json(fit/"alignment.json",{"canvas":list(SIZE),"idle":idle,
        "idle_head_proxy_px":skin_landmarks(idle_art,idle["top"]),
        "changed_textures":len(pending),"groups":manifest["groups"],"poses":records})


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","work","out"):
        parser.add_argument(arg,type=Path)
    prepare(**vars(parser.parse_args()))
