"""Build Kurumi's editable, procedural VRM 1.0 prototype with Python 3.10+."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SPEC = spec_from_file_location("avatar_geometry", ROOT.parent / "koyomi" / "build_vrm.py")
base = module_from_spec(SPEC)
sys.dont_write_bytecode = True
SPEC.loader.exec_module(base)

VERSION = "v01-alpha02"
SCALE = 1.57 / 1.490
SOURCE = "https://github.com/tyamada/manga-prompt-kit/tree/main/"
PALETTE = {
    "hair": "#9f4c34", "hair light": "#ad593b", "hair shade": "#763623",
    "hair sheen": "#d28259",
    "shirt": "#faf7ff", "shirt shade": "#c6c5df", "shirt fold": "#dedbeb",
    "ribbon": "#f4c32f", "ribbon shade": "#d29c1e", "ribbon highlight": "#f9dd70",
    "skirt": "#34394f", "fold": "#24293d", "sock": "#333950", "shoe": "#603d30",
    "watch face": "#fff4d3", "watch hands": "#614936", "teeth": "#fff3e8",
}
CUSTOM = {"idea", "determined", "noticed"}
PONY = ("ponyRoot", "ponyUpper", "ponyMiddle", "ponyLower", "ponyEnd", "ponyTip")
VOWELS = ("aa", "ih", "ou", "ee", "oh")


def color(name):
    if name not in PALETTE:
        return base.rgb(name)
    value = PALETTE[name]
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def add_blouse(model):
    model.rings("Neck", "skin", [
        (1.142, 0, 0, .036, .031), (1.178, 0, 0, .031, .028),
        (1.240, 0, .011, .030, .028),
    ], ["chest", "neck", "head"], 32)
    model.rings("Tucked white blouse", "shirt", [
        (.752, 0, -.003, .101, .063), (.789, 0, -.003, .107, .066),
        (.829, 0, -.004, .107, .061), (.908, 0, -.006, .101, .059),
        (.988, 0, -.008, .108, .057), (1.053, 0, -.006, .124, .065),
        (1.105, 0, -.008, .142, .059), (1.138, 0, -.009, .133, .045),
        (1.171, 0, -.004, .040, .029),
    ], ["hips", "hips", "spine", "spine", "chest", "chest", "chest", "chest", "chest"], 48)
    model.tube("Blouse placket", "shirt fold", [
        ((0, y, z), .005, .002) for y, z in
        ((.764, .061), (.830, .058), (.899, .054), (.990, .052), (1.079, .060))
    ], [[("hips", 1)], [("spine", 1)], [("spine", 1)], [("chest", 1)], [("chest", 1)]])
    for y, z, bone in ((.799, .064, "spine"), (.862, .060, "spine"),
                       (.934, .058, "spine"), (.998, .058, "chest")):
        base.button(model, "Mother-of-pearl button", 0, y, z, .0033, "shirt", bone)
    for sign, side in ((-1, "right"), (1, "left")):
        model.surface(side + " collar", "shirt shade", [
            (sign * .032, 1.183, .027), (sign * .065, 1.132, .043),
            (sign * .043, 1.102, .058), (sign * .018, 1.131, .059),
            (sign * .002, 1.108, .063),
        ], [(0, 1, 3), (1, 2, 3), (0, 3, 4)], "chest")
        model.tube(side + " golden bow loop", "ribbon", [
            ((sign * .006, 1.113, .075), .009, .005),
            ((sign * .026, 1.116, .084), .015, .009),
            ((sign * .043, 1.124, .077), .023, .007),
            ((sign * .058, 1.126, .067), .020, .003),
            ((sign * .060, 1.125, .066), .016, .002),
        ], "chest", 22)
        model.surface(side + " golden bow tail", "ribbon shade", [
            (sign * .005, 1.113, .079), (sign * .026, 1.111, .082),
            (sign * .049, 1.060, .073), (sign * .034, 1.067, .075),
            (sign * .020, 1.052, .073),
        ], [(0, 1, 3), (1, 2, 3), (0, 3, 4)], "chest")
    model.ellipsoid("Golden bow knot", "ribbon highlight", (0, 1.113, .087),
                    (.011, .012, .008), "chest")


def add_sleeve(model, side, sign):
    upper, forearm, hand = (side + joint for joint in ("UpperArm", "LowerArm", "Hand"))
    sleeve = [
        (.073, .022, .028), (.105, .029, .035), (.139, .035, .039), (.169, .041, .042),
        (.222, .041, .038), (.281, .035, .034), (.326, .034, .032),
        (.355, .032, .031), (.373, .032, .030),
    ]
    weights = [[("chest", 1)], [("chest", .8), (upper, .2)],
               [("chest", .42), (upper, .58)]] + [[(upper, 1)]] * 3
    weights += [[(upper, .5), (forearm, .5)], [(forearm, 1)], [(forearm, 1)]]
    model.tube(side + " blouse sleeve", "shirt",
               [((sign * x, y, -.005), r, d)
                for (x, r, d), y in zip(sleeve, (1.108, 1.114, 1.123, *([1.137] * 6)))],
               weights, 24)
    model.tube(side + " rolled cuff", "shirt fold", [
        ((sign * x, 1.137, -.004), r, d) for x, r, d in
        ((.347, .033, .031), (.353, .036, .033), (.365, .035, .032),
         (.378, .030, .028), (.381, .027, .026))
    ], forearm, 24)
    model.tube(side + " exposed forearm", "skin", [
        ((sign * x, 1.137, -.002), r, d) for x, r, d in
        ((.366, .025, .024), (.397, .025, .022), (.444, .021, .017),
         (.481, .017, .013), (.492, .017, .013))
    ], [[(forearm, 1)]] * 3 + [[(forearm, .75), (hand, .25)], [(hand, 1)]], 24)


def add_watch(model):
    model.tube("Left wrist yellow watch strap", "ribbon", [
        ((x, 1.137, -.002), .019, .015) for x in (.466, .481)
    ], "leftLowerArm", 36)
    model.ellipsoid("Left wrist watch bezel", "ribbon shade", (.473, 1.137, .014),
                    (.012, .012, .004), "leftLowerArm")
    model.ellipsoid("Left wrist watch face", "watch face", (.473, 1.137, .017),
                    (.0095, .0095, .003), "leftLowerArm")
    for end in ((.474, 1.143, .021), (.468, 1.135, .021)):
        model.tube("Watch hand", "watch hands", [
            ((.473, 1.137, .021), .0009, .0005), (end, .0006, .0005),
        ], "leftLowerArm", 8)


def add_skirt(model):
    rings = [(.575, .173, .116), (.616, .164, .109), (.688, .143, .091),
             (.749, .114, .070), (.773, .105, .064)]
    segments = 90
    pleat = (1, 1, .985, .91, .89)
    points = [(rx * math.cos(i * base.TAU / segments) * pleat[i % 5],
               y, -.004 + rz * math.sin(i * base.TAU / segments) * pleat[i % 5])
              for y, rx, rz in rings for i in range(segments)]
    faces = base.grid_faces(len(rings), segments, True)
    for name, material, bands in (("Skirt pleats", "skirt", (0, 1, 4)),
                                  ("Skirt pleat folds", "fold", (2, 3))):
        model.surface(name, material, points,
                      [face for i, face in enumerate(faces) if (i // 2) % 5 in bands], "hips")
    model.rings("Skirt lining", "fold", [
        (.604, 0, -.004, .141, .087), (.679, 0, -.004, .128, .078),
        (.756, 0, -.004, .109, .064),
    ], "hips", 48)
    model.rings("Skirt waistband", "fold", [
        (.749, 0, -.004, .113, .070), (.775, 0, -.004, .109, .069),
    ], "hips", 48)


def add_fringe(model):
    fringe = [(.013, -.078, 1.334, .018), (.022, -.048, 1.354, .020),
              (.030, -.024, 1.369, .016), (.034, -.002, 1.336, .019),
              (.038, .022, 1.351, .017), (.046, .059, 1.364, .017),
              (.049, .091, 1.347, .016)]
    profile = [(0, .18), (.23, .85), (.48, 1), (.69, .82), (.86, .47), (1, .04)]
    for i, (root, tip, height, width) in enumerate(fringe):
        controls = []
        for t, thickness in profile:
            x = root + (tip - root) * t ** 1.17
            y = 1.477 + (height - 1.477) * t + .005 * math.sin(math.pi * t)
            z = (.026 + (.093 - .026) * t ** .68) if y > 1.448 else (
                base.face_z(x, y) + .012 + .009 * (1 - t))
            controls.append(((x, y, z), width * thickness, .003 + .007 * thickness))
        model.tube(f"Fringe {i + 1}", "hair light" if i % 3 == 1 else "hair",
                   smooth_profile(controls), "head", 18)
        marks = [(base.add(p, (0, 0, depth + .0006)), r * width_factor, .001)
                 for (p, r, depth), width_factor in zip(controls[1:4], (.12, .56, .14))]
        model.tube(f"Fringe sheen {i + 1}", "hair sheen", smooth_profile(marks), "head", 10)


def add_hair(model):
    rows, segments = 24, 64
    points = []
    for row in range(rows):
        fraction = .003 + .997 * row / (rows - 1)
        for i in range(segments):
            angle = i * base.TAU / segments
            front = max(0, math.sin(angle))
            turn = fraction * (2.10 - .95 * front ** 2 + .21 * max(0, -math.sin(angle)) ** 2)
            rib = 1 + .017 * math.sin(13 * angle) * fraction
            points.append((math.cos(angle) * .104 * math.sin(turn) * rib,
                           1.353 + .137 * math.cos(turn),
                           -.015 + .106 * math.sin(turn) * math.sin(angle) * rib))
    model.surface("Swept-back scalp", "hair", points, [
        tuple(reversed(face)) for face in base.grid_faces(rows, segments, True)
    ], "head")
    add_fringe(model)
    for sign in (-1, 1):
        for i in range(3):
            spread = .010 * i
            profile = [
                ((sign * (.047 + spread), 1.452 - spread, .064), .010, .009),
                ((sign * (.089 + spread), 1.392 - spread, .051), .015, .011),
                ((sign * (.103 + spread), 1.320 - spread, .032), .013, .010),
                ((sign * (.096 + spread), 1.268 - spread, .034), .010, .008),
                ((sign * (.075 + spread), 1.255 - spread, .048), .005, .004),
                ((sign * (.066 + spread), 1.269 - spread, .059), .0008, .001),
            ]
            model.tube(f"Cheek curl {sign} {i + 1}", "hair light" if i == 1 else "hair shade",
                       smooth_profile(profile), "head", 16)
    add_ponytail(model)


def add_ponytail(model):
    pivots = [(.050, 1.464, -.084), (.094, 1.518, -.128), (.142, 1.473, -.171),
              (.148, 1.375, -.182), (.119, 1.287, -.158), (.151, 1.225, -.144)]
    parent = "head"
    for name, point in zip(PONY, pivots):
        model.bone(name, parent, point)
        parent = name
    for i in range(12):
        angle = i * base.TAU / 12
        model.ellipsoid(f"Scrunchie ruffle {i + 1}", "ribbon highlight" if i % 3 == 0 else "ribbon",
                        (.054 + .024 * math.cos(angle), 1.471 + .025 * math.sin(angle),
                         -.083 - .012 * math.sin(angle)), (.011, .012, .012), "head")
    for i in range(11):
        phase = i * base.TAU / 11
        fan = math.cos(phase) * .039
        depth = math.sin(phase) * .023
        tip_y = (i % 4) * .014
        points = [(.052 + fan * .42, 1.468, -.095 + depth * .6),
                  (.085 + fan * .84, 1.504 + fan * .36, -.126 + depth),
                  (.135 + fan, 1.481 + fan * .20, -.163 + depth),
                  (.171 + fan, 1.427, -.184 + depth),
                  (.151 + fan, 1.372, -.180 + depth),
                  (.123 + fan, 1.336, -.165 + depth),
                  (.135 + fan, 1.288 + tip_y * .26, -.158 + depth),
                  (.155 + fan, 1.252 + tip_y * .63, -.145 + depth),
                  (.151 + fan, 1.229 + tip_y, -.133 + depth),
                  (.125 + fan * .58 + .013 * math.sin(phase), 1.230 + tip_y, -.124 + depth),
                  (.115 + fan * .42 + .021 * math.sin(phase), 1.246 + tip_y, -.121 + depth)]
        widths = [.010, .015, .018, .017, .016, .014, .012, .010, .007, .004, .0009]
        schedule = [(0, 0), (0, .6), (1, .55), (2, 0), (2, .6), (3, 0),
                    (3, .62), (4, 0), (4, .2), (4, .35), (4, .4)]
        weights = [[(PONY[j], 1 - blend), (PONY[j + 1], blend)] if blend
                   else [(PONY[j], 1)] for j, blend in schedule]
        material = ("hair", "hair light", "hair", "hair shade")[i % 4]
        controls = smooth_profile([(p, r, r * .74) for p, r in zip(points, widths)])
        skin = interpolate_skin(weights)
        model.tube(f"Wavy ponytail lock {i + 1}", material, controls, skin, 16)


SUBSTEPS = (0, 1 / 3, 2 / 3)


def smooth_profile(profile):
    points, widths, depths = zip(*profile)
    controls = []
    for i, (start, end) in enumerate(zip(points, points[1:])):
        prior, following = points[max(0, i - 1)], points[min(len(points) - 1, i + 2)]
        for t in SUBSTEPS:
            # Catmull–Rom follows the original cross-section centers without corners.
            center = tuple(.5 * (2 * b + (-a + c) * t
                                 + (2 * a - 5 * b + 4 * c - d) * t ** 2
                                 + (-a + 3 * b - 3 * c + d) * t ** 3)
                           for a, b, c, d in zip(prior, start, end, following))
            controls.append((center, (1 - t) * widths[i] + t * widths[i + 1],
                             (1 - t) * depths[i] + t * depths[i + 1]))
    return controls + [profile[-1]]


def interpolate_skin(weights):
    skin = []
    for a, b in zip(weights, weights[1:]):
        start_weights, end_weights = dict(a), dict(b)
        joints = sorted(start_weights.keys() | end_weights.keys())
        for t in SUBSTEPS:
            skin.append([(joint, value) for joint in joints
                         if (value := (1 - t) * start_weights.get(joint, 0)
                             + t * end_weights.get(joint, 0)) > 0])
    return skin + [weights[-1]]


def add_expressions(model):
    base.make_face(model)
    replaced = {"Nose", "Nose bridge", "Mouth opening"}
    model.parts = [part for part in model.parts if part[0] not in replaced]
    model.ellipsoid("Nose tip", "skin", (0, 1.292, .078), (.0074, .0085, .0067), "head")
    for name, _, points, _, _, morphs in model.parts:
        side = 1 if name.endswith(" L") else -1
        if "blink" in morphs:
            for key, rise in (("blink", -.0050), ("happy", .0060)):
                morphs[key] = eyelid_delta(points, side, rise, name.startswith("Lashes "))
            morphs["blinkLeft" if side > 0 else "blinkRight"] = morphs["blink"]
        if name.startswith("Brow "):
            for key, lift, slope in (
                ("idea", .010 if side > 0 else .004, .11),
                ("noticed", .008 if side > 0 else -.002, .17),
                ("determined", -.003, .24),
                ("surprised", .009, -.02),
            ):
                morphs[key] = [(0, offset, base.face_z(x, y + offset) - base.face_z(x, y))
                               for x, y, _ in points
                               for offset in (lift + slope * (abs(x) - .040),)]
        if "lookUp" in morphs:
            morphs["idea"] = morphs["lookUp"]
            morphs["noticed"] = morphs["lookLeft"]
    add_mouth(model)


def eyelid_delta(points, side, rise, lashes):
    """Close all layers of one eye onto the same curve and bury the iris at full closure."""
    deltas = []
    for x, y, z in points:
        t = max(-1, min(1, (x - .040 * side) / .025))
        curve = 1.328 + rise * (1 - t * t) - .004 * t * t - .002 * t * side
        depth = z - base.face_z(x, y)
        if lashes:
            neutral = 1.328 + .0178 * math.sqrt(1 - t * t) - .004 * t * t - .002 * t * side
            changed = curve + (y - neutral)
            target_depth = depth
        else:
            changed = curve + (y - 1.328) * .025
            target_depth = -.00045
        deltas.append((0, changed - y, base.face_z(x, changed) + target_depth - z))
    return deltas


# Width, height above and below the mouth line, and corner lift and asymmetry.
MOUTH = {
    "rest": (.0180, .0007, .0007, .0023, 0),
    "happy": (.0215, .0029, .0034, .0073, 0),
    "surprised": (.0118, .0072, .0094, -.0014, 0),
    "idea": (.0187, .0014, .0020, .0044, .0022),
    "determined": (.0205, .0018, .0028, .0042, .0008),
    "noticed": (.0146, .0037, .0043, .0001, -.0007),
    "aa": (.0173, .0065, .0108, .0010, 0),
    "ih": (.0214, .0020, .0037, .0029, 0),
    "ou": (.0098, .0034, .0064, -.0002, 0),
    "ee": (.0202, .0033, .0058, .0027, 0),
    "oh": (.0126, .0055, .0085, -.0005, 0),
}


def mouth_points(shape, *, teeth):
    width, upper, lower, lift, tilt = shape
    points = []
    for i in range(-12, 13):
        t = (i / 12) * (.68 if teeth else 1)
        x = width * t
        center = 1.264 + lift * t * t + tilt * t
        arch = max(.008, (1 - t * t) ** .72)
        top = center + upper * arch
        bottom = center - lower * arch
        depth = .003
        if teeth:
            top -= .12 * (top - bottom)
            bottom = top - (.18 + .06 * (1 - (i / 12) ** 2)) * (upper + lower) * arch
            depth = .002 if shape == MOUTH["rest"] else .004
        points.extend((x, y, base.face_z(x, y) + depth) for y in (top, bottom))
    return points


def add_mouth(model):
    for name, material, teeth in (("Mouth opening", "mouth", False),
                                   ("Upper teeth", "teeth", True)):
        neutral = mouth_points(MOUTH["rest"], teeth=teeth)
        morphs = {key: [base.sub(pose, rest) for pose, rest in
                        zip(mouth_points(shape, teeth=teeth), neutral)]
                  for key, shape in MOUTH.items() if key != "rest"}
        base.strip(model, name, material, neutral[::2], neutral[1::2], "head", morphs)


def make_model():
    model = base.Model()
    base.skeleton(model)
    add_blouse(model)
    add_skirt(model)
    for side, sign in (("right", -1), ("left", 1)):
        start = len(model.parts)
        base.make_limbs(model, side, sign)
        # The reusable extremities follow the two original, long-sleeve meshes.
        assert [part[0] for part in model.parts[start:start + 2]] == [
            side + " sleeve", side + " ribbed cuff",
        ]
        del model.parts[start:start + 2]
        add_sleeve(model, side, sign)
    add_watch(model)
    add_expressions(model)
    add_hair(model)
    model.bones = {name: (parent, base.mul(position, SCALE))
                   for name, (parent, position) in model.bones.items()}
    model.parts = [
        (name, material, [base.mul(point, SCALE) for point in points], faces, weights,
         {key: [base.mul(delta, SCALE) for delta in deltas] for key, deltas in morphs.items()})
        for name, material, points, faces, weights, morphs in model.parts
    ]
    return model


def configure_vrm(document, indices):
    vrm = document["extensions"]["VRMC_vrm"]
    vrm["meta"].update(name="三輪くるみ / Kurumi Miwa", version=VERSION,
                       authors=["こまいろ日和 / Komairo Hiyori"],
                       references=[SOURCE + "examples/published/kurumi-profile",
                                   "https://github.com/tyamada/manga-prompt-kit/tree/f424e24a35c3dabfb02f3bf73e18684a6d748f20/live2d/kurumi",
                                   "https://github.com/tyamada/kurumi-live2d"])
    bones = vrm["humanoid"]["humanBones"]
    for name in PONY:
        del bones[name]
    for annotation in vrm["firstPerson"]["meshAnnotations"]:
        if document["nodes"][annotation["node"]]["name"].startswith("Wavy ponytail"):
            annotation["type"] = "thirdPersonOnly"
    expressions = vrm["expressions"]
    expressions["custom"] = {name: expressions["preset"].pop(name) for name in sorted(CUSTOM)}
    # Keep visemes active with expressions, with reduced amplitude on the round mouths.
    expressions["preset"]["surprised"]["overrideMouth"] = "blend"
    expressions["custom"]["noticed"]["overrideMouth"] = "blend"
    for name in ("idea", "noticed"):
        expressions["custom"][name]["overrideLookAt"] = "block"
    vrm["lookAt"]["offsetFromHeadBone"] = base.mul(vrm["lookAt"]["offsetFromHeadBone"], SCALE)
    document["extensionsUsed"].append("VRMC_springBone")
    document["extensions"]["VRMC_springBone"] = {
        "specVersion": "1.0",
        "colliders": [
            {"node": indices[bone], "shape": {"sphere": {
                "offset": base.mul(offset, SCALE), "radius": radius * SCALE,
            }}}
            for bone, offset, radius in (
                ("head", (0, .098, -.018), .098),
                ("chest", (.104, .107, -.016), .056),
                ("chest", (-.104, .107, -.016), .056),
            )
        ],
        "colliderGroups": [{"name": "Head and shoulder clearance", "colliders": [0, 1, 2]}],
        "springs": [{
            "name": "High ponytail",
            "colliderGroups": [0],
            "joints": [
                {"node": indices[name], "hitRadius": radius * SCALE, "stiffness": stiffness,
                 "gravityPower": .09, "gravityDir": [0, -1, 0], "dragForce": .54}
                for name, radius, stiffness in zip(
                    PONY[1:], (.017, .022, .024, .020, .011), (.92, .73, .58, .49, .43))
            ],
        }],
    }


def preview(path, model):
    width, height, gap = 346, 650, 8
    rest = {"rightUpperArm": 73, "leftUpperArm": -73}
    wave = {**rest, "rightUpperArm": 19, "rightLowerArm": -104, "rightHand": 5}
    panels = [base.render_view(model, (width, height), yaw, pose, expression,
                               palette=color, viewport=(height * .55, height * .945))
              for yaw, pose, expression in (
                  (0, rest, None), (-math.pi / 2, rest, None),
                  (math.pi, rest, None), (-.29, wave, "happy"),
              )]
    stride = width * 3
    divider = bytes((232, 221, 222)) * gap
    pixels = b"".join(divider.join(panel[row * stride:(row + 1) * stride] for panel in panels)
                      for row in range(height))
    base.write_png(path, width * len(panels) + gap * (len(panels) - 1), height, pixels)


def expression_preview(path, model):
    width, height, gap = 238, 260, 6
    panels = [
        base.render_view(model, (width, height), 0, {}, key, palette=color,
                         viewport=(555, 947))
        for key in (None, "happy", "surprised", "idea", "determined", "noticed")
    ]
    stride = width * 3
    divider = bytes((232, 221, 222)) * gap
    cells = [
        b"".join(divider.join(panel[row * stride:(row + 1) * stride] for panel in group)
                 for row in range(height))
        for group in (panels[:3], panels[3:])
    ]
    columns = width * 3 + gap * 2
    pixels = (divider[:3] * columns * gap).join(cells)
    base.write_png(path, columns, 2 * height + gap, pixels)


def articulation_preview(path, model):
    width, height = 210, 166
    rows = [({"happy": .72, key: 1} for key in VOWELS),
            ({"blinkLeft": weight, "lookUp": .35} for weight in (0, .25, .5, .75, 1))]
    stride = width * 3
    combined = bytearray()
    for row in rows:
        panels = [base.render_view(model, (width, height), 0, {}, keys, palette=color,
                                   viewport=(660, 1028)) for keys in row]
        for y in range(height):
            combined.extend(b"".join(panel[y * stride:(y + 1) * stride] for panel in panels))
    base.write_png(path, width * len(VOWELS), height * len(rows), combined)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model = make_model()
    name = f"kurumi-vr-{VERSION}"
    base.VrmWriter().save(args.output_dir / f"{name}.vrm", model, color=color,
                          configure=configure_vrm)
    if args.preview:
        preview(args.output_dir / f"{name}-preview.png", model)
        expression_preview(args.output_dir / f"{name}-expressions.png", model)
        articulation_preview(args.output_dir / f"{name}-articulation.png", model)
    print(f"{len(model.bones)} bones, {len(model.parts)} meshes, "
          f"{sum(len(part[3]) for part in model.parts)} triangles")


if __name__ == "__main__":
    main()
