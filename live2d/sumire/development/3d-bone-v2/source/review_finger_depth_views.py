"""Compare the baked finger skeleton with the registered palm-turn artwork."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from bake_finger_depth import BEND, FINGERS
from palm_gesture import PalmPose, bind_arm
from project_bones import PRESENT, PRESENT_DIGITS, PRESENT_JOINTS
from register_motion_views import ART, scale
from review_arm_articulation import value
from review_individual_fingers import CHAIN, COLORS, DIGITS, guides
from review_motion_views import read_poses
from review_palm_view_fit import camera

SAMPLES = (29, 34, 39, 48, 65, 69, 74)


def baked_chains(measurements):
    result = {}
    with measurements.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if not row["input"].endswith("R"):
                continue
            hand = row["mesh"][row["mesh"].index("Hand"):].split("Segment")[0]
            key = (hand, row["digit"], int(row["segment"]), float(row["bend"]))
            result[key] = np.array([[float(row[f"{node}_{axis}"]) for axis in "xyz"]
                                    for node in ("root", "tip")])
    return result


def active_hand(visibility, p):
    return next(hand for hand, a, b in visibility if float(a) <= p <= float(b))


def adjusted_keys(time, p, hand, cel_phase, before, baked):
    adjusted = {k: v.copy() for k, v in before.items()}
    # The CSV stores the registered wrist-space positions before the four
    # existing planar arm controls. The base wrist is the common anchor.
    pose = PalmPose(bind_arm(), p)
    cel = PalmPose(bind_arm(), cel_phase[hand])
    pivots = ("shoulderR", "elbowR", "wristR", "MiddleMCPR")
    rotations = [(math.radians(limit * value(curve, time)), before[pivot][:2])
                 for pivot, limit, curve in zip(pivots, (7, 8, 10, 8), PRESENT_JOINTS.values())]
    for digit, curve in zip(FINGERS, PRESENT_DIGITS.values()):
        amount = value(curve, time)
        points = []
        for segment in range(1, 4):
            states = np.array([baked[hand, digit, segment, k] for k in BEND])
            segment_xyz = np.array([[np.interp(amount, BEND, states[:, node, axis])
                                     for axis in range(3)] for node in range(2)])
            if segment == 1:
                points.append(segment_xyz[0])
            points.append(segment_xyz[1])
        for node, v in zip(DIGITS[digit], points):
            v[:2] = pose.wrist + pose.hand @ np.linalg.solve(cel.hand, v[:2]-cel.wrist)
            v[2] += pose.bones_3d[2,2]-cel.bones_3d[2,2]
            for angle, center in rotations[:3 if digit == "Thumb" else 4]:
                c, s = math.cos(angle), math.sin(angle)
                v[:2] = center + np.array(((c,-s),(s,c))) @ (v[:2]-center)
            adjusted[node] = v
    return adjusted


def render(key_file, out):
    root = ART.parent.parent
    visibility = list(csv.reader((root/"source/parts/palm-visibility.csv").open()))
    cel_phase = {hand:(float(lo)+float(hi))/2 for hand,lo,hi in visibility}
    cel_phase.update(HandR=0, HandRPresent=1)
    before_poses = read_poses(root/"verification/palm-motion-bones-3d.csv","present","joint")
    baked = baked_chains(key_file)
    views = json.loads((ART/"landmarks.json").read_text(encoding="utf-8"))
    front = json.loads((ART/"palm-front-landmarks.json").read_text(encoding="utf-8"))
    for view in ("front", "side", "45"):
        sheet = Image.new("RGB", (231*len(SAMPLES), 456), "#f6f4f7")
        for i, n in enumerate(SAMPLES):
            time = n/24
            p = value(PRESENT, time)
            before, _ = guides(before_poses, time)
            after = adjusted_keys(time, p, active_hand(visibility, p), cel_phase, before, baked)
            is_hold = p >= .86
            scene = "palm-present" if is_hold else "palm-turn"
            if view == "front":
                info = front
                picture = Image.open(ART/front["image"]).convert("RGB").resize(front["sample"])
                if not is_hold:
                    picture = Image.new("RGB", picture.size, "#f1eef2")
            else:
                mark = views[scene]
                info = mark[view]
                picture = Image.open(ART/f"{scene}.png").convert("RGB").resize(mark["sample"])
            x, y = info["shoulder"]
            box = (x-35,y-18,x+175,y+159) if view != "front" else (x-141,y-18,x+69,y+159)
            crop = picture.crop(box)
            ratio = 219/crop.width
            crop = crop.resize((219, round(crop.height*ratio)), Image.Resampling.LANCZOS)
            anchor = (np.asarray(info["shoulder"])-box[:2])*ratio
            for j, (label, pose) in enumerate((("Base depth guide", before), ("Depth keys", after))):
                x0, y0 = i*231+5, j*221+13
                sheet.paste(crop, (x0, y0+23))
                draw = ImageDraw.Draw(sheet)
                draw.text((x0,y0), f"{label}  {time:.3f} s", fill="#30283c")
                screen = {k: tuple(camera(v-pose["shoulderR"],view)/scale(info)*ratio+
                                   anchor+[x0,y0+23]) for k,v in pose.items()}
                draw.line([screen[k] for k in CHAIN], fill="#504461", width=3)
                for digit, color in zip(FINGERS, COLORS):
                    line = [screen[k] for k in DIGITS[digit]]
                    draw.line(line, fill=color, width=2)
                    for a,b in line:
                        draw.ellipse((a-2,b-2,a+2,b+2), fill=color)
                a,b = screen["wristR"]
                draw.ellipse((a-4,b-4,a+4,b+4), outline="#30283c")
        sheet.save(out/f"finger-depth-reference-{view}.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keys", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.keys, args.output)
