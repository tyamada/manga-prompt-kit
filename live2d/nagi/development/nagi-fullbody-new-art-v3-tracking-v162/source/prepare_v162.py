"""Register six Explain drawings and apply their arm and hair to adjacent exposure cels."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v157/source"))
from prepare_v157 import SCALE, copy_inputs, ease, flow, premultiply, register, write_json

ART = DEV / "nagi-fullbody-new-art-v3-tracking-v161/motion-art"
IDLE = DEV / "nagi-fullbody-new-art-v3/art/idle.png"
# Visual centers of the right shoulder, elbow and wrist, in 640 × 960 pixels.
# The last point is a reference at the tip of the middle finger.
KEYS = {
    20: (ART / "explain-0667.png", [(253,238),(226,328),(175,378),(123,418)],
         [(251,234),(224,329),(195,365),(150,405)]),
    23: (ART / "explain-0767.png", [(250,236),(235,328),(181,343),(133,369)],
         [(251,234),(235,335),(214,346),(164,364)]),
    25: (DEV / "nagi-fullbody-new-art-v3-tracking-v156/motion-art/explain-0833.png",
         [(253,234),(235,332),(207,344),(173,359)], [(250,234),(232,330),(208,345),(173,358)]),
    27: (ART / "explain-0900.png", [(251,237),(235,330),(205,336),(169,353)],
         [(252,235),(235,330),(211,339),(171,359)]),
    32: (ART / "explain-1067.png", [(251,236),(238,336),(193,334),(125,337)],
         [(250,233),(238,344),(216,347),(161,360)]),
    37: (ART / "explain-1233.png", [(251,236),(240,337),(196,345),(129,357)],
         [(251,234),(238,351),(216,352),(164,365)]),
}
IDLE_ARM = [(251,234),(234,358),(216,476)]
WINDOW = (109, 218, 297, 446)
RADIUS = np.array([32., 37., 31., 24.], np.float32)
STRENGTH = {20:.56,23:.68,25:.46,27:.72,32:.65,37:.62}


def sample(pixels, x, y):
    return cv2.remap(pixels, x.astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR)


def displacement(x, y, origin, vectors):
    offset = np.stack((x, y), axis=-1)[..., None, :] - origin
    squared = np.sum(offset**2, axis=-1)
    weight = np.exp(-squared / RADIUS**2)
    return (weight @ vectors) / np.maximum(weight.sum(axis=-1, keepdims=True), .13)


def load_cel(work, row):
    with Image.open(work / f"{row[0]}.png") as image:
        return image.convert("RGBA")


def main(base, work, output):
    cv2.setNumThreads(2)
    work.mkdir(parents=True, exist_ok=True)
    copy_inputs(base, work)
    preview = output / "preview"
    drawings = preview / "registered-art"
    drawings.mkdir(parents=True, exist_ok=True)

    refs, audit = {}, {}
    for frame, (path, authored, model) in KEYS.items():
        fitted, idle, measurements = register(path, IDLE)
        refs[frame] = premultiply(np.asarray(fitted))
        fitted.save(drawings / f"explain-{frame:03}.png", optimize=True)
        audit[frame] = {**measurements, "drawing": path.name, "drawing_joints_xy": authored[:3],
                        "v161_joints_xy": model[:3], "idle_joints_xy": IDLE_ARM,
                        "joints_are_visual_estimates": True}
    idle.save(drawings / "idle.png", optimize=True)

    with (base / "sprites.csv").open(encoding="ascii", newline="") as stream:
        rows = {row[0]: row for row in csv.reader(stream)}
    start_x, start_y, end_x, end_y = WINDOW
    left = int((start_x - 20) / SCALE)
    top = int(start_y / SCALE)
    right = int(np.ceil((end_x - 20) / SCALE))
    bottom = int(np.ceil(end_y / SCALE))
    v, u = np.indices((bottom - top, right - left), dtype=np.float32)
    x, y = (u + left) * SCALE + 20, (v + top) * SCALE
    source, boxes = {}, {}

    for frame in range(16, 43):
        pose = frame + 68
        name = f"ExplainJoined47_{pose:03}"
        row = rows[name]
        old_left, old_top = map(int, row[1:3])
        image = load_cel(base, row)
        ext_name = f"ExplainFingerExtension157_{pose:03}"
        merged_left = min(left, old_left)
        merged = Image.new("RGBA", (image.width + old_left - merged_left, image.height))
        if ext_name in rows:
            ext = rows[ext_name]
            merged.alpha_composite(load_cel(base, ext),
                                   (int(ext[1]) - merged_left, int(ext[2]) - old_top))
        merged.alpha_composite(image, (old_left - merged_left, 0))
        box = (left - merged_left, top - old_top, right - merged_left, bottom - old_top)
        source[frame] = premultiply(np.asarray(merged.crop(box)))
        boxes[frame] = name, ext_name, merged_left, merged, box

    # Key drawings supply the arm, sleeve and rear locks. Existing joint motion
    # supplies most of the displacement, which prevents jumps between drawings.
    prepared = {}
    for key, (_, authored, old) in KEYS.items():
        authored, old = np.float32(authored), np.float32(old)
        shift = np.clip((authored - old) * .29, -9, 9)
        corrected = old + shift
        guide_delta = displacement(x, y, corrected, authored - corrected)
        target = sample(refs[key], x + guide_delta[..., 0], y + guide_delta[..., 1])
        source_delta = displacement(x, y, corrected, -shift)
        posed = sample(source[key], u + source_delta[..., 0]/SCALE, v + source_delta[..., 1]/SCALE)

        # Refine the fabric registration locally after aligning joint centers.
        residual = flow(posed, target, 5/SCALE)
        target = sample(target, u + residual[..., 0]*.56, v + residual[..., 1]*.56)
        radial = ease((x-start_x)/10)*ease((end_x-x)/22)*ease((y-start_y)/20)*ease((end_y-y)/14)
        arm = ease((385-y)/17)*ease((np.interp(y,[220,265,320,379],[282,278,271,228])-x)/14)
        hair = ease((x-np.interp(y,[340,380,435],[195,187,211])) / 13)
        hair *= ease((np.interp(y,[352,380,420,446],[267,266,260,249])-x)/12)*ease((y-353)/18)
        confidence = STRENGTH[key] * radial * np.maximum(arm, hair*.75)
        if key == 25:
            # Keep the approved little-finger edge at the exact existing key.
            confidence *= np.maximum(ease((x-204)/14), ease((y-371)/8))
        region = radial * np.maximum(arm,hair*.85)
        if key == 25:
            region *= np.maximum(ease((x-202)/15), ease((y-371)/8))
        prepared[key] = (target, confidence*region, source_delta*region[...,None])

    changes = []
    timeline = [15, *KEYS, 43]
    for frame, original in source.items():
        lo, hi = next((a,b) for a,b in zip(timeline,timeline[1:]) if a < frame <= b)
        weight = float(ease((frame-lo)/(hi-lo)))
        field = np.zeros((*original.shape[:2],2),dtype=np.float32)
        swatches = []
        for key, amount in ((lo,1-weight),(hi,weight)):
            if not amount or key not in prepared:
                continue
            target, confidence, position = prepared[key]
            if frame != key:
                vector = flow(original, source[key], 21/SCALE)
                tx, ty = u+vector[...,0], v+vector[...,1]
                target, confidence, position = (sample(layer,tx,ty) for layer in (target,confidence,position))
            field += position * amount
            swatches.append((target,confidence*amount))

        if 21 <= frame <= 29:
            edge_guard = np.maximum(ease((x-203)/14),ease((y-372)/9))
            protect = 1-(1-edge_guard)*float(ease((4.5-abs(frame-25))/3.5))
            field *= protect[...,None]
            swatches = [(target,amount*protect) for target,amount in swatches]

        moved = sample(original,u+field[...,0]/SCALE,v+field[...,1]/SCALE)
        alpha = moved[...,3]
        rgb = moved[...,:3]/np.maximum(alpha[...,None],1e-5)
        color = rgb.copy()
        soft = cv2.GaussianBlur(moved,(0,0),2.15)
        soft_rgb = soft[...,:3]/np.maximum(soft[...,3:4],1e-5)
        for target, amount in swatches:
            ref_alpha = target[...,3]
            ref_color = target[...,:3]/np.maximum(ref_alpha[...,None],1e-5)
            same_material = 1-ease((np.max(np.abs(rgb-ref_color),axis=2)-.17)/.27)
            # Sample ink and cloth on the aligned interior. A single moved cel
            # supplies coverage, so the hand cannot acquire a second outline.
            reliability = ease((ref_alpha-.42)/.47)*ease((alpha-.22)/.54)*same_material
            soft_ref = cv2.GaussianBlur(target,(0,0),2.15)
            soft_ref_rgb = soft_ref[...,:3]/np.maximum(soft_ref[...,3:4],1e-5)
            source_ink = rgb-soft_rgb
            ref_ink = ref_color-soft_ref_rgb
            ink_alignment = 1-ease((np.max(np.abs(source_ink-ref_ink),axis=2)-.035)/.095)
            # Keep the existing crease where two narrow lines still disagree.
            difference = (soft_ref_rgb-soft_rgb)+(ref_ink-source_ink)*ink_alignment[...,None]
            color += difference*(amount*reliability)[...,None]

        hand = ease((230-x)/26)*ease((y-294)/21)*ease((418-y)/18)
        correction = sum(amount for _,amount in swatches)
        crisp = np.clip((alpha-.24)/.52,0,1)
        alpha += (crisp-alpha)*hand*correction*.8
        output_patch = np.uint8(np.rint(np.clip(np.dstack((color,alpha)),0,1)*255))
        name, ext_name, merged_left, merged, box = boxes[frame]
        # Preserve the original sprite bounds, with the same extension beneath it
        # where an outward adjustment reaches past the original left edge.
        row = rows[name]
        old_left, old_top = map(int, row[1:3])
        current_image = load_cel(base,row)
        merged.paste(Image.fromarray(output_patch),box[:2])
        offset = old_left - merged_left
        main = merged.crop((offset,0,offset+current_image.width,current_image.height))
        main.save(work/f"{name}.png",optimize=True)
        extension = merged.crop((0,0,offset,merged.height))
        extent = extension.getbbox()
        if extent:
            extension.crop(extent).save(work/f"{ext_name}.png",optimize=True)
            rows[ext_name] = [ext_name,str(merged_left+extent[0]),str(old_top+extent[1]),"99",row[4]]
        else:
            rows.pop(ext_name,None)
        changes.append({"frame":frame,"sprite":name,"extension":bool(extent)})

    with (work/"sprites.csv").open("w",encoding="ascii",newline="") as stream:
        csv.writer(stream).writerows(rows.values())
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v161","tracking-v162")
                    .replace("追従 v161","追従 v162"), encoding="utf-8")
    write_json(preview/"registration.json", audit)
    write_json(preview/"edits.json", {"key_frames": list(KEYS), "frames":changes})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "work", "output"):
        parser.add_argument(name, type=Path)
    main(**vars(parser.parse_args()))
