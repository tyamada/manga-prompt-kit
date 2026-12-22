"""Bake per-phalanx depth, projected mesh and draw-order keys for Cubism."""
import argparse
import csv
import json
import math
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from finger_cutouts import FINGERS, guides
from palm_gesture import PalmPose, bind_arm, skeleton

ROOT = Path(__file__).resolve().parents[1]
BEND = (-1, -.5, 0, .5, 1)
JOINTS = {
    digit: ("CMC", "MCP", "IP", "Tip") if digit == "Thumb" else ("MCP", "PIP", "DIP", "Tip")
    for digit in FINGERS
}
# Degrees at the three joints when the single-finger control is fully bent.
ANGLES = {
    "Thumb": (7, 12, 11),
    "Index": (8, 18, 12),
    "Middle": (8, 18, 12),
    "Ring": (7, 16, 11),
    "Little": (7, 15, 10),
}


def unit(v):
    return v / np.linalg.norm(v)


def rotate(axis, angle):
    x, y, z = axis
    cross = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0)))
    cos = math.cos(angle)
    return cos * np.eye(3) + math.sin(angle) * cross + (1 - cos) * np.outer(axis, axis)


def blend(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def digit_bind(name, digit, present):
    side = name[4]
    pose = PalmPose(bind_arm(), present) if side == "R" else None
    projected = pose.hand if pose else np.eye(2)
    wrist = bind_arm()[2] if pose else np.array([405., 458.])
    origin = pose.wrist if pose else wrist
    base, middle, tip = guides(name)[FINGERS.index(digit)]
    nodes = pose.posed_fingers() if pose else skeleton()
    names = tuple(digit + joint + side for joint in JOINTS[digit])
    measured = np.array([nodes[j] for j in names])
    lengths = np.linalg.norm(np.diff(measured, axis=0), axis=1)
    distal_joint = middle + (tip - middle) * lengths[1] / sum(lengths[1:])
    path = np.array((base, middle, distal_joint, tip))
    xy = origin + (path - wrist) @ projected.T
    xyz = np.column_stack((xy, measured[:, 2]))
    across = nodes["IndexMCP" + side] - nodes["LittleMCP" + side]
    if not pose:
        across = across * [1, -1, 1]
    return path, xyz, unit(across), projected, wrist, origin


def articulate(xyz, across, digit, amount):
    steps = np.diff(xyz, axis=0)
    out = [xyz[0]]
    transforms = []
    current = np.eye(3)
    for step, degrees in zip(steps, ANGLES[digit]):
        direction = unit(step)
        across_joint = across - direction * np.dot(across, direction)
        axis = unit(across_joint)
        # Flexion bends to the palm side, which rolls with the registered hand.
        current = current @ rotate(axis, math.radians(amount * degrees))
        transforms.append(current)
        out.append(out[-1] + current @ step)
    return np.array(out), transforms


def path_position(points, path):
    steps = np.diff(path, axis=0)
    lengths = np.linalg.norm(steps, axis=1)
    offsets = points[:, None, :] - path[:-1]
    t = np.clip(np.sum(offsets * steps, axis=2) / lengths**2, 0, 1)
    distance = np.linalg.norm(offsets - t[:, :, None] * steps, axis=2)
    index = np.argmin(distance, axis=1)
    total = np.r_[0, np.cumsum(lengths)]
    travel = total[index] + lengths[index] * t[np.arange(len(points)), index]
    return index, travel, total


def deform(points, bind, digit, amount):
    path, xyz, across, projected, wrist, origin = bind
    moved, transforms = articulate(xyz, across, digit, amount)
    _, distance, joins = path_position(points, path)
    # Every segment mesh uses this same field so the section edges remain joined.
    z = np.interp(distance, joins, xyz[:, 2])
    vertices = np.column_stack((origin + (points - wrist) @ projected.T, z))
    deformed = [moved[i] + (vertices - xyz[i]) @ matrix.T
                for i, matrix in enumerate(transforms)]
    handoff = blend((distance[:, None] - joins[1:3] + 4) / 8)
    result = (deformed[0] * (1 - handoff[:, :1]) +
              deformed[1] * (handoff[:, :1] - handoff[:, 1:]) +
              deformed[2] * handoff[:, 1:])
    hold_root = blend(distance / 11)[:, None]
    xy = vertices[:, :2] + (result[:, :2] - vertices[:, :2]) * hold_root
    return wrist + (xy - origin) @ np.linalg.inv(projected).T


def split_segments(image, path, top_left):
    painted = np.asarray(image)
    alpha = painted[:, :, 3]
    ys, xs = np.indices(alpha.shape)
    coords = np.c_[xs.ravel() + top_left[0], ys.ravel() + top_left[1]]
    labels, _, _ = path_position(coords, path)
    labels = labels.reshape(alpha.shape)
    solid = cv2.erode((alpha == 255).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    plates = []
    composite = Image.new("RGBA", image.size)
    for segment in range(3):
        owned = labels == segment
        if not np.any(owned & (alpha > 0)):
            continue
        overlap = cv2.dilate(owned.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
        data = painted.copy()
        data[~(owned | (overlap & solid)), 3] = 0
        piece = Image.fromarray(data)
        composite.alpha_composite(piece)
        plates.append((segment, piece))
    rgba = np.asarray(composite)
    if not np.array_equal(rgba[alpha > 0], painted[alpha > 0]) or np.any(rgba[:, :, 3] != alpha):
        raise ValueError("Segment split changed the original visible pixels")
    return plates


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.reader(file))


def put_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file, lineterminator="\n").writerows(rows)


def bake(output):
    if output.exists():
        raise FileExistsError("Use an empty build destination: " + str(output))
    (output / "runtime").mkdir(parents=True)
    shutil.copytree(ROOT / "source", output / "source",
                    ignore=shutil.ignore_patterns("*.cmo3", "*.psd", "__pycache__"))
    shutil.copytree(ROOT / "runtime", output / "runtime", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.moc3", "texture_*.png"))
    (output / "verification").mkdir()
    src = ROOT / "source/parts"
    dst = output / "source/parts"
    layers = read_csv(src / "layers.csv")
    inputs = {r[0]: r[1] for r in read_csv(src / "individual-fingers.csv")}
    crops = {r[0]: tuple(map(int, r[1:])) for r in read_csv(src / "bone-recut-sampling.csv")}
    poses = {name: (float(lo) + float(hi))/2 for name, lo, hi in read_csv(src / "palm-visibility.csv")}
    poses.update(HandR=0, HandRPresent=1, HandL=0)
    bind = {(hand, digit): digit_bind(hand, digit, present)
            for hand, present in poses.items() for digit in FINGERS}
    bands = {}
    for hand in poses:
        depths = np.concatenate([bind[hand, digit][1][:, 2] for digit in FINGERS])
        bands[hand] = (np.mean(depths), max(1.8, np.ptp(depths) / 15))

    output_layers, forms = [], []
    measurements = [("mesh", "input", "present", "digit", "segment", "bend", "draw_order",
                     "root_x", "root_y", "root_z", "tip_x", "tip_y", "tip_z", "length")]
    for row in layers:
        name, parent, draw, mode, *bounds = row
        if name not in inputs:
            output_layers.append(row)
            continue
        index = name.index("Hand")
        digit, hand = name[6:index], name[index:]
        registered = bind[hand, digit]
        path, xyz, across, *_ = registered
        x, y, _, _ = map(int, bounds)
        with Image.open(src / (name + ".png")) as im:
            pieces = split_segments(im, path, (x, y))
        left, top, right, bottom = crops[name]
        w, h = right-left, bottom-top
        xx, yy = np.meshgrid(np.linspace(left, right, max(2, w//9)+1),
                             np.linspace(top, bottom, max(2, h//9)+1))
        points = np.c_[xx.ravel(), yy.ravel()]
        keys = [deform(points, registered, digit, v) if v else points for v in BEND]
        center, bin_width = bands[hand]
        for i, (segment, piece) in enumerate(pieces):
            mesh = name if i == 0 else name + "Segment" + str(segment+1)
            l, t, r, b = piece.getchannel("A").getbbox()
            piece.crop((l,t,r,b)).save(dst / (mesh + ".png"))
            for key, (amount, xy) in enumerate(zip(BEND, keys)):
                moved, _ = articulate(xyz, across, digit, amount)
                a, tip = moved[segment:segment+2]
                z = (a[2] + tip[2]) / 2
                order = int(np.clip(round(260+(z-center)/bin_width), 253, 268))
                forms.append((mesh, inputs[name], key, order, *xy.round(6).ravel()))
                measurements.append((mesh, inputs[name], poses[hand], digit, segment+1, amount,
                                     order, *a.round(6), *tip.round(6), round(np.linalg.norm(tip-a),6)))
                if amount == 0:
                    output_layers.append((mesh, parent, order, mode, x+l,y+t,x+r,y+b))
            crops[mesh] = crops[name]
    put_csv(dst / "layers.csv", output_layers)
    put_csv(dst / "bone-recut-sampling.csv", [(k,*b) for k,b in crops.items()])
    put_csv(dst / "finger-depth-forms.csv", forms)
    put_csv(output / "verification/finger-depth-keys.csv", measurements)


def refresh_runtime(output):
    runtime = output / "runtime"
    model = runtime / "sumire-3d-bone-v2.model3.json"
    profiles = json.loads(model.read_text(encoding="utf-8"))
    textures = sorted(runtime.glob("texture_*.png"))
    if not textures or not (runtime / profiles["FileReferences"]["Moc"]).is_file():
        raise FileNotFoundError("Export the SDK 5.0 runtime before updating its references")
    profiles["FileReferences"]["Textures"] = [path.name for path in textures]
    model.write_text(json.dumps(profiles, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--refresh-runtime", action="store_true",
                     help="set the exported model's texture references after Cubism export")
    args = cli.parse_args()
    if args.refresh_runtime:
        refresh_runtime(args.output)
    else:
        bake(args.output)
