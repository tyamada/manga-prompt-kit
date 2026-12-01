"""Build Koyomi's VRM 1.0 prototype and an optional three-view PNG.

Run with Python 3.10+ from any directory. Uses only the standard library.
"""

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parent
TAU = 2 * math.pi
SOURCE = "https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi"

COLORS = {
    "skin": "#ffcfb5", "ear": "#ed9e87", "blush": "#efa896",
    "hair": "#a94f35", "hair light": "#bb6145", "hair shade": "#743625",
    "hair sheen": "#d28262", "clip": "#f57e79", "clip edge": "#88382f",
    "eye white": "#fff6eb", "iris edge": "#4d261b", "iris": "#90502e",
    "iris light": "#be724a", "ink": "#321d1b", "glint": "#ffffff",
    "brow": "#794232", "mouth": "#6c352f", "tongue": "#eb9187",
    "cardigan": "#ef7771", "knit": "#df6661", "knit shadow": "#bc4f50",
    "shirt": "#f5f4fa", "shirt shade": "#d4d6e8", "ribbon": "#ad352e",
    "ribbon shade": "#792622", "skirt": "#303650", "fold": "#22283c",
    "sock": "#2b314a", "shoe": "#693c2d", "sole": "#38241e",
}


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, factor):
    return tuple(x * factor for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def unit(a):
    length = math.sqrt(dot(a, a))
    return mul(a, 1 / length) if length > 1e-12 else (0, 1, 0)


def rgb(name):
    value = COLORS[name].lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def linear(channel):
    value = channel / 255
    return value / 12.92 if value < 0.04045 else ((value + 0.055) / 1.055) ** 2.4


class Model:
    def __init__(self):
        self.bones = {}
        self.parts = []

    def bone(self, name, parent, position):
        self.bones[name] = parent, position

    def surface(self, name, material, points, faces, weights, morphs=None):
        if isinstance(weights, str):
            weights = [[(weights, 1.0)]] * len(points)
        self.parts.append((name, material, points, faces, weights, morphs or {}))

    def rings(self, name, material, rings, weights, segments=24, dent=None):
        """A closed vertical mesh. Each ring gives y, x/z center, and x/z radii."""
        points = []
        for y, x, z, rx, rz in rings:
            for index in range(segments):
                angle = TAU * index / segments
                fold = 1 if dent is None else dent(index)
                points.append((x + rx * math.cos(angle) * fold,
                               y, z + rz * math.sin(angle) * fold))
        ring_weights = [weights] * len(rings) if isinstance(weights, str) else weights
        vertex_weights = [
            [(item, 1.0)] if isinstance(item, str) else item
            for item in ring_weights for _ in range(segments)
        ]
        faces = grid_faces(len(rings), segments, wrap=True)
        faces += [(0, i, i + 1) for i in range(1, segments - 1)]
        base = len(points) - segments
        faces += [(base, base + i + 1, base + i) for i in range(1, segments - 1)]
        self.surface(name, material, points, faces, vertex_weights)

    def tube(self, name, material, controls, weights, segments=12):
        """Sweep elliptical cross-sections through 3D control points."""
        points = []
        for i, (center, radius, depth) in enumerate(controls):
            tangent = unit(sub(controls[min(i + 1, len(controls) - 1)][0],
                               controls[max(i - 1, 0)][0]))
            axis = unit(cross(tangent, (0, 0, 1)))
            radial = unit(cross(axis, tangent))
            for j in range(segments):
                angle = TAU * j / segments
                points.append(add(center, add(mul(axis, radius * math.cos(angle)),
                                              mul(radial, depth * math.sin(angle)))))
        faces = grid_faces(len(controls), segments, wrap=True)
        faces += [(0, i, i + 1) for i in range(1, segments - 1)]
        base = len(points) - segments
        faces += [(base, base + i + 1, base + i) for i in range(1, segments - 1)]
        if isinstance(weights, str):
            weights = [[(weights, 1.0)]] * len(controls)
        self.surface(name, material, points, faces,
                     [weight for weight in weights for _ in range(segments)])

    def ellipsoid(self, name, material, center, radius, bone):
        x, y, z = center
        rx, ry, rz = radius
        rings = []
        for i in range(13):
            turn = math.pi * i / 12
            width = max(0.001, math.sin(turn))
            rings.append((y - ry * math.cos(turn), x, z, rx * width, rz * width))
        self.rings(name, material, rings, bone, segments=24)


def grid_faces(rows, cols, wrap=False):
    faces = []
    for row in range(rows - 1):
        for col in range(cols if wrap else cols - 1):
            a = row * cols + col
            b = row * cols + (col + 1) % cols
            faces.extend(((a, a + cols, b), (b, a + cols, b + cols)))
    return faces


def strip(model, name, material, top, bottom, bone, morphs=None):
    points = [point for pair in zip(top, bottom) for point in pair]
    faces = []
    for i in range(0, len(points) - 2, 2):
        faces.extend(((i, i + 1, i + 2), (i + 2, i + 1, i + 3)))
    model.surface(name, material, points, faces, bone, morphs)


def button(model, name, x, y, z, radius, material, bone):
    model.ellipsoid(name, material, (x, y, z), (radius, radius, .0036), bone)


def skeleton(model):
    for name, parent, point in (
        ("hips", None, (0, .765, 0)), ("spine", "hips", (0, .872, 0)),
        ("chest", "spine", (0, 1.030, 0)), ("neck", "chest", (0, 1.172, 0)),
        ("head", "neck", (0, 1.245, 0)),
    ):
        model.bone(name, parent, point)
    for side, sign in (("right", -1), ("left", 1)):
        for name, parent, point in (
            ("Shoulder", "chest", (.090, 1.137, 0)),
            ("UpperArm", side + "Shoulder", (.137, 1.137, 0)),
            ("LowerArm", side + "UpperArm", (.328, 1.137, 0)),
            ("Hand", side + "LowerArm", (.489, 1.137, 0)),
            ("UpperLeg", "hips", (.061, .755, 0)),
            ("LowerLeg", side + "UpperLeg", (.062, .457, .004)),
            ("Foot", side + "LowerLeg", (.065, .063, 0)),
            ("Toes", side + "Foot", (.065, .031, .064)),
        ):
            model.bone(side + name, parent, (sign * point[0], *point[1:]))


# Cross-section measured from chin to scalp, in meters.
HEAD = [
    (1.223, 0, .026, .002, .003), (1.232, 0, .022, .028, .040),
    (1.248, 0, .013, .053, .061), (1.270, 0, .003, .072, .076),
    (1.293, 0, -.002, .081, .084), (1.322, 0, -.006, .085, .087),
    (1.354, 0, -.008, .086, .089), (1.384, 0, -.011, .083, .087),
    (1.414, 0, -.015, .072, .077), (1.438, 0, -.018, .050, .058),
    (1.455, 0, -.018, .002, .003),
]


def face_z(x, y):
    for low, high in zip(HEAD, HEAD[1:]):
        if y <= high[0]:
            t = max(0, (y - low[0]) / (high[0] - low[0]))
            _, _, z, rx, rz = [a + t * (b - a) for a, b in zip(low, high)]
            return z + rz * math.sqrt(max(.03, 1 - (x / rx) ** 2))
    return -.016


def face_patch(model, name, material, x, y, rx, ry, depth, *, blink=False, almond=False, gaze=False):
    points = [(x, y, face_z(x, y) + depth)]
    faces = []
    for ring in range(1, 4):
        for i in range(28):
            theta = TAU * i / 28
            factor = ring / 3
            px = x + rx * math.cos(theta) * factor
            py = y + ry * math.sin(theta) * factor
            if almond:
                py -= (.005 * (math.cos(theta) ** 2) * factor +
                       .002 * math.cos(theta) * factor * (1 if x > 0 else -1))
            points.append((px, py, face_z(px, py) + depth))
    faces = [(0, 1 + i, 1 + (i + 1) % 28) for i in range(28)]
    faces.extend(tuple(i + 1 for i in face) for face in grid_faces(3, 28, True))
    morphs = {}
    if blink:
        for name_key, closed in (("blink", True), ("happy", True), ("surprised", False)):
            movements = []
            for px, py, pz in points:
                if closed:
                    local = (px - x) / .026
                    curve = (.007 if name_key == "happy" else -.004) * (1 - local ** 2)
                    ty = y + curve + (py - y) * .065
                    tz = face_z(px, ty) - .004
                else:
                    ty = y + (py - y) * 1.16
                    tz = face_z(px, ty) + depth
                movements.append((0, ty - py, tz - pz))
            morphs[name_key] = movements
    if gaze:
        for key, dx, dy in (("lookLeft", .003, 0), ("lookRight", -.003, 0),
                            ("lookUp", 0, .002), ("lookDown", 0, -.002)):
            morphs[key] = [(dx, dy, face_z(px + dx, py + dy) + depth - pz)
                           for px, py, pz in points]
    model.surface(name, material, points, faces, "head", morphs)


def face_line(model, name, material, points_2d, thickness, depth, *, eyelid=None):
    top = [(x, y + thickness / 2, face_z(x, y + thickness / 2) + depth)
           for x, y in points_2d]
    bottom = [(x, y - thickness / 2, face_z(x, y - thickness / 2) + depth)
              for x, y in points_2d]
    morphs = {}
    if eyelid:
        cx, cy = eyelid
        for key, curve in (("blink", -.004), ("happy", .007), ("surprised", .016)):
            deltas = []
            for upper, lower in zip(top, bottom):
                for x, y, z in (upper, lower):
                    px = (x - cx) / .025
                    ty = cy + curve * max(0, 1 - px * px) + (y - (upper[1] + lower[1]) / 2)
                    deltas.append((0, ty - y, face_z(x, ty) + depth - z))
            morphs[key] = deltas
    strip(model, name, material, top, bottom, "head", morphs)


def make_face(model):
    model.rings("Face", "skin", HEAD, "head", 64)
    model.ellipsoid("Nose", "skin", (0, 1.293, .079), (.009, .013, .009), "head")
    model.ellipsoid("Nose bridge", "skin", (0, 1.305, .077), (.007, .015, .006), "head")
    for side, sign in (("R", -1), ("L", 1)):
        cx, ey = .040 * sign, 1.328
        model.ellipsoid("Ear " + side, "skin", (.079 * sign, 1.303, .005),
                        (.015, .025, .010), "head")
        model.ellipsoid("Ear inner " + side, "ear", (.086 * sign, 1.305, .012),
                        (.006, .014, .003), "head")
        face_patch(model, "Cheek " + side, "blush", .058 * sign, 1.294, .012, .004, .0019)
        face_patch(model, "Sclera " + side, "eye white", cx, ey, .025, .019, .0026,
                   blink=True, almond=True)
        for label, mat, dx, dy, rx, ry, depth in (
            ("Iris rim", "iris edge", 0, -.001, .0125, .0173, .0036),
            ("Iris", "iris", 0, -.0014, .0108, .0151, .0044),
            ("Iris lower", "iris light", 0, -.0092, .0085, .0066, .0051),
            ("Pupil", "ink", 0, .001, .0054, .0111, .0058),
            ("Large catchlight", "glint", -.004, .008, .0044, .0053, .0067),
            ("Small catchlight", "glint", .0045, -.006, .002, .0022, .0065),
        ):
            face_patch(model, label + " " + side, mat, cx + dx, ey + dy, rx, ry,
                       depth, blink=True, gaze=True)
        upper = [(cx + i * .005, ey + .0178 * math.sqrt(max(0, 1 - (i / 5) ** 2))
                  - .004 * (i / 5) ** 2 - .002 * i / 5 * sign) for i in range(-5, 6)]
        face_line(model, "Lashes " + side, "ink", upper, .0039, .007, eyelid=(cx, ey))
        brow = [(cx + i * .0049, 1.365 - .005 * (i / 4) ** 2 - .002 * i / 4 * sign)
                for i in range(-4, 5)]
        face_line(model, "Brow " + side, "brow", brow, .0028, .003)

    vertices_top = []
    vertices_bottom = []
    morphs = defaultdict(list)
    for i in range(-10, 11):
        t = i / 10
        x = .019 * t
        base = 1.264 + .0034 * t ** 2
        upper, lower = base + .00075, base - .00075
        for points, y, edge in ((vertices_top, upper, 1), (vertices_bottom, lower, -1)):
            z = face_z(x, y) + .003
            points.append((x, y, z))
            for key, width, opening, lift in (
                ("happy", 1.25, .006, .003), ("surprised", .62, .011, 0),
                ("aa", .91, .011, 0), ("ih", 1.24, .004, .001),
                ("ou", .46, .0058, 0), ("ee", 1.13, .0067, .001), ("oh", .63, .009, 0),
            ):
                nx = x * width
                ny = y + edge * opening * (1 - t * t) + lift * t * t
                morphs[key].append((nx - x, ny - y, face_z(nx, ny) + .003 - z))
    strip(model, "Mouth opening", "mouth", vertices_top, vertices_bottom, "head", morphs)


def make_hair(model):
    points = []
    segments = 64
    rows = 22
    for j in range(rows):
        fraction = .005 + .995 * j / (rows - 1)
        for i in range(segments):
            angle = TAU * i / segments
            front = max(0, math.sin(angle))
            end = 2.53 - 1.32 * front ** 3
            turn = fraction * end
            x_radius = .107 * math.sin(turn) + .031 * fraction ** 4 * (1 - front)
            ripple = 1 + .025 * math.sin(11 * angle) * fraction ** 2
            y = 1.353 + .137 * math.cos(turn) + .006 * math.sin(9 * angle) * fraction ** 4
            z = -.017 + .108 * math.sin(turn) * math.sin(angle)
            points.append((x_radius * math.cos(angle) * ripple, y, z))
    model.surface("Rounded bob shell", "hair", points,
                  [tuple(reversed(face)) for face in grid_faces(rows, segments, True)], "head")

    for sign, side in ((-1, "R"), (1, "L")):
        for i in range(6):
            phase = math.pi * i / 5
            x = sign * (.105 * math.cos(phase / 2) + .003)
            z = -.010 - .099 * math.sin(phase / 2)
            tip = x * .81
            model.tube("Bob tips " + side + str(i), "hair shade" if i % 2 else "hair", [
                ((x * .80, 1.355, z * .83), .013, .014),
                ((x, 1.288, z), .019, .013),
                ((x * .99, 1.248, z + .001), .015, .010),
                ((tip, 1.222 + .0026 * (i % 3), z + .009), .001, .002),
            ], "head")
        for i in range(3):
            spread = .010 * i
            model.tube("Side lock " + side + str(i),
                       "hair light" if i == 1 else "hair", [
                ((sign * (.053 + spread), 1.438 - spread, .052), .012, .012),
                ((sign * (.082 + spread), 1.389 - spread, .052 - spread), .014, .012),
                ((sign * (.091 + spread), 1.323 - spread, .040 - spread), .013, .011),
                ((sign * (.096 + spread), 1.268 - spread, .024 - spread), .012, .009),
                ((sign * (.084 + spread), 1.233 + spread, .030 - spread), .0011, .0015),
            ], "head", 16)

    fringe = [
        (.011, -.061, 1.342, .015), (.022, -.033, 1.355, .018),
        (.026, -.007, 1.343, .019), (.028, .017, 1.350, .017),
        (.031, .044, 1.369, .017), (.035, .067, 1.344, .014),
    ]
    for i, (root, end, low, width) in enumerate(fringe):
        controls = []
        for t, radius in ((0, .0035), (.24, width * .81), (.52, width),
                          (.76, width * .69), (.91, width * .40), (1, .0009)):
            y = 1.463 + (low - 1.463) * t
            x = root + (end - root) * (t ** 1.25)
            z = face_z(x, y) + .010 + .012 * (1 - t) + .004 * math.sin(t * math.pi)
            if t == 0:
                z = .037
            controls.append(((x, y, z), radius, .0032 + .006 * math.sin(t * math.pi)))
        model.tube("Swept fringe " + str(i), "hair light" if i in (1, 3) else "hair",
                   controls, "head", 16)
        if i in (0, 2, 4, 5):
            glint = [(add(pos, (0, .001, thick + .0007)), r * .35, .0011)
                     for pos, r, thick in controls[1:4]]
            glint[0] = (glint[0][0], .001, .0008)
            glint[-1] = (glint[-1][0], .001, .0008)
            model.tube("Fringe sheen " + str(i), "hair sheen", glint, "head", 10)

    def clip_point(x, y, z):
        return -.081 + x + y * .24, 1.379 + y - x * .29, z + x * .58

    for material, inset, z in (("clip edge", 0, .069), ("clip", .0013, .071)):
        outer = [clip_point(x, y, z) for x, y in (
            (-.015 + inset, -.010 + inset), (.015 - inset, -.010 + inset),
            (.015 - inset, .010 - inset), (-.015 + inset, .010 - inset))]
        inner = [clip_point(x, y, z) for x, y in (
            (-.008 - inset, -.004 - inset), (.008 + inset, -.004 - inset),
            (.008 + inset, .004 + inset), (-.008 - inset, .004 + inset))]
        faces = []
        for i in range(4):
            j = (i + 1) % 4
            faces.extend(((i, j, i + 4), (j, j + 4, i + 4)))
        model.surface("Single right hair clip", material, outer + inner, faces, "head")


def make_clothes(model):
    model.rings("Neck", "skin", [
        (1.142, 0, 0, .036, .031), (1.178, 0, 0, .031, .028),
        (1.240, 0, .011, .030, .028)], ["chest", "neck", "head"], 32)
    torso = [
        (.758, 0, -.003, .128, .074), (.789, 0, -.004, .129, .075),
        (.835, 0, -.004, .118, .071), (.905, 0, -.007, .101, .060),
        (.984, 0, -.008, .106, .062), (1.046, 0, -.006, .119, .069),
        (1.108, 0, -.009, .143, .061), (1.139, 0, -.009, .135, .047),
        (1.170, 0, -.004, .044, .033),
    ]
    model.rings("Coral cardigan", "cardigan", torso,
                ["hips", "hips", "spine", "spine", "chest", "chest", "chest", "chest", "chest"], 48)
    model.rings("Knit hem", "knit", [
        (.757, 0, -.003, .131, .076), (.768, 0, -.003, .133, .077),
        (.792, 0, -.004, .132, .077)], "hips", 64,
        dent=lambda i: .984 if i % 2 else 1)
    model.surface("White blouse inset", "shirt", [
        (-.056, 1.154, .040), (.056, 1.154, .040), (.037, 1.103, .054),
        (.024, 1.035, .062), (0, 1.011, .061), (-.024, 1.035, .062),
        (-.037, 1.103, .054), (0, 1.114, .063)],
        [(i, (i + 1) % 7, 7) for i in range(7)], "chest")
    for sign, side in ((-1, "R"), (1, "L")):
        model.surface("Blouse collar " + side, "shirt shade", [
            (sign * .033, 1.189, .024), (sign * .061, 1.133, .048),
            (sign * .056, 1.110, .056), (sign * .019, 1.136, .059),
            (sign * .004, 1.115, .062)],
            [(0, 1, 3), (1, 2, 3), (0, 3, 4)], "chest")
        model.tube("V-neck knit " + side, "knit", [
            ((sign * .054, 1.152, .044), .006, .004),
            ((sign * .048, 1.100, .053), .007, .004),
            ((sign * .030, 1.046, .059), .007, .004),
            ((sign * .002, 1.004, .063), .006, .0035),
        ], "chest")
        x = sign * .073
        strip(model, "Patch pocket " + side, "knit",
              [(x - .031, .879, .047), (x, .878, .054), (x + .031, .879, .047)],
              [(x - .026, .827, .051), (x, .823, .059), (x + .026, .827, .051)], "spine")

        model.tube("Ribbon bow " + side, "ribbon", [
            ((sign * .004, 1.119, .073), .008, .004),
            ((sign * .026, 1.119, .079), .018, .006),
            ((sign * .048, 1.121, .071), .022, .004),
            ((sign * .053, 1.119, .065), .013, .002),
        ], "chest")
        model.surface("Ribbon tail " + side, "ribbon shade", [
            (sign * .004, 1.118, .072), (sign * .020, 1.114, .083),
            (sign * .047, 1.065, .071), (sign * .019, 1.057, .073)],
            [(0, 1, 2), (0, 2, 3)], "chest")
    model.ellipsoid("Ribbon knot", "ribbon", (0, 1.117, .080), (.011, .012, .009), "chest")
    model.tube("Button placket", "knit", [
        ((0, 1.010, .061), .007, .003), ((0, .948, .056), .008, .004),
        ((0, .875, .061), .008, .004), ((0, .800, .072), .009, .004),
        ((0, .759, .074), .009, .003),
    ], [[("chest", 1)], [("spine", 1)], [("spine", 1)], [("hips", 1)], [("hips", 1)]])
    for y, z, bone in ((.980, .064, "chest"), (.915, .062, "spine"),
                       (.851, .070, "spine"), (.790, .079, "hips")):
        button(model, "Coral button rim", 0, y, z, .0075, "knit shadow", bone)
        button(model, "Coral button", 0, y, z + .002, .0056, "cardigan", bone)

    skirt = [(.611, 0, -.003, .167, .113), (.648, 0, -.004, .158, .106),
             (.708, 0, -.004, .144, .097), (.763, 0, -.004, .124, .078)]
    # Keep the hem open and use a separate closed, opaque lining.
    points = []
    faces = grid_faces(len(skirt), 80, True)
    for y, x, z, rx, rz in skirt:
        for index in range(80):
            angle = TAU * index / 80
            fold = (1, 1, .98, .86, .88)[index % 5]
            points.append((x + rx * math.cos(angle) * fold,
                           y + .004 * math.cos(angle * 2), z + rz * math.sin(angle) * fold))
    for material, group in (("skirt", (0, 1, 4)), ("fold", (2, 3))):
        model.surface("Pleated skirt " + material, material, points,
                      [face for i, face in enumerate(faces) if ((i // 2) % 5) in group], "hips")
    model.rings("Inner skirt lining", "fold", [
        (.636, 0, -.004, .133, .088), (.686, 0, -.004, .132, .079),
        (.758, 0, -.004, .119, .069)], "hips", 40)
    for side, sign in (("right", -1), ("left", 1)):
        make_limbs(model, side, sign)


def make_limbs(model, side, sign):
    upper, lower, hand = (side + s for s in ("UpperArm", "LowerArm", "Hand"))
    sleeve = [(.106, .030, .036), (.127, .038, .040), (.150, .043, .045), (.209, .040, .039),
              (.287, .033, .034), (.325, .034, .034), (.361, .033, .032),
              (.429, .032, .031), (.459, .028, .027), (.478, .022, .019)]
    model.tube(side + " sleeve", "cardigan",
               [((sign * x, 1.137, -.007), r, d) for x, r, d in sleeve],
               [[("chest", 1)], [("chest", .55), (upper, .45)]] + [[(upper, 1)]] * 3 +
               [[(upper, .53), (lower, .47)]] + [[(lower, 1)]] * 4,
               segments=24)
    model.tube(side + " ribbed cuff", "knit", [
        ((sign * .453, 1.137, -.007), .029, .027),
        ((sign * .473, 1.137, -.006), .027, .025),
        ((sign * .489, 1.137, -.004), .023, .021),
    ], lower, 24)
    model.tube(side + " palm", "skin", [
        ((sign * .479, 1.137, -.002), .019, .012),
        ((sign * .514, 1.135, .001), .022, .013),
        ((sign * .544, 1.134, .003), .020, .011),
        ((sign * .550, 1.134, .003), .015, .009),
    ], hand, 20)
    for i, (finger, length) in enumerate((("Index", .049), ("Middle", .054),
                                           ("Ring", .048), ("Little", .037))):
        y = 1.149 - i * .0095
        parent = hand
        for j, joint in enumerate(("Proximal", "Intermediate", "Distal")):
            name = side + finger + joint
            model.bone(name, parent, (sign * (.541 + j * length / 3), y, .003))
            parent = name
        controls = [((sign * x, y - .0012 * j, .003 + .002 * j), r, r * .78)
                    for j, (x, r) in enumerate(((.537, .0051), (.550, .0051),
                                               (.541 + length * .60, .0042),
                                               (.541 + length, .0028),
                                               (.544 + length, .0009)))]
        model.tube(side + " " + finger, "skin", controls, [
            [(hand, 1)], [(side + finger + "Proximal", 1)],
            [(side + finger + "Intermediate", 1)], [(side + finger + "Distal", 1)],
            [(side + finger + "Distal", 1)]])
    thumb = [((sign * .502, 1.128, .006), .009, .008),
             ((sign * .519, 1.110, .014), .008, .006),
             ((sign * .534, 1.103, .016), .005, .004),
             ((sign * .544, 1.101, .016), .0014, .0014)]
    for i, joint in enumerate(("Metacarpal", "Proximal", "Distal")):
        parent = hand if i == 0 else side + "Thumb" + ("Metacarpal", "Proximal")[i - 1]
        model.bone(side + "Thumb" + joint, parent, thumb[i][0])
    model.tube(side + " thumb", "skin", thumb, [
        [(side + "ThumbMetacarpal", 1)], [(side + "ThumbProximal", 1)],
        [(side + "ThumbDistal", 1)], [(side + "ThumbDistal", 1)]])
    thigh, calf, foot, toes = (side + n for n in ("UpperLeg", "LowerLeg", "Foot", "Toes"))
    model.rings(side + " thigh and knee", "skin", [
        (.329, .066 * sign, -.004, .039, .034),
        (.377, .065 * sign, -.007, .036, .034),
        (.421, .061 * sign, .001, .033, .033),
        (.452, .061 * sign, .005, .035, .035),
        (.477, .058 * sign, .001, .037, .035),
        (.561, .059 * sign, -.006, .048, .049),
        (.654, .059 * sign, -.003, .047, .041),
        (.742, .054 * sign, -.004, .038, .039),
    ], [calf, calf, calf, [(calf, .5), (thigh, .5)], thigh, thigh, thigh, thigh], 32)
    model.rings(side + " navy sock", "sock", [
        (.055, .065 * sign, .001, .025, .027), (.100, .065 * sign, -.007, .023, .023),
        (.188, .066 * sign, -.012, .025, .026), (.262, .066 * sign, -.010, .035, .033),
        (.316, .066 * sign, -.005, .040, .036), (.345, .066 * sign, -.003, .040, .035),
    ], [foot, calf, calf, calf, calf, calf], 32)
    sole = [(.0, .066 * sign, .027, .040, .071), (.006, .066 * sign, .028, .047, .077),
            (.018, .066 * sign, .030, .045, .076), (.023, .066 * sign, .030, .044, .074)]
    model.rings(side + " loafer sole", "sole", sole, foot, 32)
    model.rings(side + " loafer upper", "shoe", [
        (.017, .066 * sign, .029, .044, .074), (.035, .066 * sign, .028, .046, .075),
        (.050, .066 * sign, .024, .041, .068), (.064, .066 * sign, .010, .037, .052),
        (.078, .066 * sign, -.001, .028, .033),
    ], foot, 32)
    model.tube(side + " loafer strap", "sole", [
        ((.032 * sign, .046, .062), .003, .006),
        ((.049 * sign, .058, .062), .003, .006),
        ((.066 * sign, .061, .062), .003, .006),
        ((.084 * sign, .058, .062), .003, .006),
        ((.100 * sign, .046, .062), .003, .006),
    ], foot)


def make_model():
    model = Model()
    skeleton(model)
    make_clothes(model)
    make_face(model)
    make_hair(model)
    return model

class VrmWriter:
    def __init__(self):
        self.binary = bytearray()
        self.accessors = []
        self.views = []

    def accessor(self, values, component, shape, *, bounds=False, target=None):
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[shape]
        fmt, number = {"f": (5126, 4), "H": (5123, 2)}[component]
        self.binary.extend(b"\0" * (-len(self.binary) % 4))
        view = {"buffer": 0, "byteOffset": len(self.binary),
                "byteLength": len(values) * width * number}
        if target:
            view["target"] = target
        self.views.append(view)
        packer = struct.Struct("<" + component * width)
        for value in values:
            self.binary.extend(packer.pack(*value))
        result = {"bufferView": len(self.views) - 1, "componentType": fmt,
                  "count": len(values), "type": shape}
        if bounds:
            axes = list(zip(*values))
            result["min"] = [min(axis) for axis in axes]
            result["max"] = [max(axis) for axis in axes]
        self.accessors.append(result)
        return len(self.accessors) - 1

    def save(self, path, model, *, color=rgb, configure=None):
        nodes = []
        indices = {name: i for i, name in enumerate(model.bones)}
        inverse = []
        for name, (parent, point) in model.bones.items():
            position = sub(point, model.bones[parent][1]) if parent else point
            nodes.append({"name": name, "translation": position})
            if parent:
                nodes[indices[parent]].setdefault("children", []).append(indices[name])
            x, y, z = point
            inverse.append((1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1))
        skin = {"inverseBindMatrices": self.accessor(inverse, "f", "MAT4"),
                "joints": list(indices.values()), "skeleton": indices["hips"]}
        mats, meshes, bindings = {}, [], defaultdict(list)
        for name, material, vertices, faces, weights, morphs in model.parts:
            if not faces:
                raise ValueError(f"Missing faces on {name}")
            assert len(vertices) == len(weights)
            for influence in weights:
                assert 0 < len(influence) <= 4
                assert math.isclose(sum(value for _, value in influence), 1)
            joints = [tuple(indices[joint] for joint, _ in weight) + (0,) * (4 - len(weight))
                      for weight in weights]
            vals = [tuple(value for _, value in weight) + (0.0,) * (4 - len(weight))
                    for weight in weights]
            normals = vertex_normals(vertices, faces)
            attributes = {
                "POSITION": self.accessor(vertices, "f", "VEC3", bounds=True, target=34962),
                "NORMAL": self.accessor(normals, "f", "VEC3", target=34962),
                "JOINTS_0": self.accessor(joints, "H", "VEC4", target=34962),
                "WEIGHTS_0": self.accessor(vals, "f", "VEC4", target=34962),
            }
            primitive = {"attributes": attributes, "material": mats.setdefault(material, len(mats)),
                         "indices": self.accessor([(i,) for face in faces for i in face],
                                                  "H", "SCALAR", target=34963)}
            mesh = {"name": name, "primitives": [primitive]}
            node_index = len(nodes)
            if morphs:
                targets = []
                for key, deltas in morphs.items():
                    assert len(vertices) == len(deltas)
                    bindings[key].append({"node": node_index, "index": len(targets), "weight": 1})
                    targets.append({"POSITION": self.accessor(deltas, "f", "VEC3", bounds=True,
                                                                target=34962)})
                primitive["targets"] = targets
                mesh["weights"] = [0] * len(targets)
                mesh["extras"] = {"targetNames": list(morphs)}
            nodes.append({"name": name, "mesh": len(meshes), "skin": 0})
            meshes.append(mesh)

        expressions = {key: {"morphTargetBinds": binds} for key, binds in bindings.items()}
        expressions["happy"].update(overrideBlink="block", overrideLookAt="block")
        expressions["surprised"].update(overrideBlink="blend")
        vrm = {
            "specVersion": "1.0",
            "meta": {
                "name": "小坂こよみ / Koyomi Kosaka", "version": "v01",
                "authors": ["こまいろ日和 / せろくらしこーず"],
                "references": [SOURCE], "licenseUrl": "https://vrm.dev/licenses/1.0/",
                "otherLicenseUrl": "https://creativecommons.org/licenses/by/4.0/",
                "avatarPermission": "everyone", "commercialUsage": "corporation",
                "creditNotation": "required", "allowRedistribution": True,
                "allowPoliticalOrReligiousUsage": True,
                "modification": "allowModificationRedistribution",
            },
            "humanoid": {"humanBones": {name: {"node": index} for name, index in indices.items()}},
            "firstPerson": {"meshAnnotations": [
                {"node": index, "type": "thirdPersonOnly" if all(
                    weight == [("head", 1.0)] for weight in part[4]) else "both"}
                for index, part in enumerate(model.parts, len(indices))
            ]},
            "expressions": {"preset": expressions},
            "lookAt": {
                "type": "expression", "offsetFromHeadBone": [0, .083, .07],
                **{key: {"inputMaxValue": angle, "outputScale": 1}
                   for key, angle in (("rangeMapHorizontalInner", 35), ("rangeMapHorizontalOuter", 35),
                                      ("rangeMapVerticalDown", 25), ("rangeMapVerticalUp", 25))},
            },
        }
        self.binary.extend(b"\0" * (-len(self.binary) % 4))
        gltf = {
            "asset": {"version": "2.0", "generator": "build_vrm.py"},
            "scene": 0, "scenes": [{"nodes": [indices["hips"], *range(len(indices), len(nodes))]}],
            "nodes": nodes, "meshes": meshes, "skins": [skin],
            "materials": [{"name": name, "doubleSided": True, "pbrMetallicRoughness": {
                "baseColorFactor": [*(linear(channel) for channel in color(name)), 1],
                "metallicFactor": 0, "roughnessFactor": .85,
            }} for name in mats],
            "accessors": self.accessors, "bufferViews": self.views,
            "buffers": [{"byteLength": len(self.binary)}],
            "extensionsUsed": ["VRMC_vrm"], "extensions": {"VRMC_vrm": vrm},
        }
        if configure:
            configure(gltf, indices)
        document = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        document += b" " * (-len(document) % 4)
        blob = (
            struct.pack("<4sII", b"glTF", 2, 28 + len(document) + len(self.binary)) +
            struct.pack("<I4s", len(document), b"JSON") + document +
            struct.pack("<I4s", len(self.binary), b"BIN\0") + self.binary
        )
        path.write_bytes(blob)


def vertex_normals(points, faces):
    normals = [(0, 0, 0)] * len(points)
    for a, b, c in faces:
        normal = cross(sub(points[b], points[a]), sub(points[c], points[a]))
        for index in (a, b, c):
            normals[index] = add(normals[index], normal)
    return [unit(normal) for normal in normals]


def rotate_z(point, angle):
    x, y, z = point
    cosine, sine = math.cos(angle), math.sin(angle)
    return x * cosine - y * sine, x * sine + y * cosine, z


def pose_vertices(model, points, weights, angles):
    poses = {}
    for name, (parent, origin) in model.bones.items():
        pivot = origin
        angle = math.radians(angles.get(name, 0))
        if parent:
            parent_position, parent_angle = poses[parent]
            pivot = add(parent_position, rotate_z(sub(origin, model.bones[parent][1]), parent_angle))
            angle += parent_angle
        poses[name] = pivot, angle
    result = []
    for point, influence in zip(points, weights):
        output = (0, 0, 0)
        for name, weight in influence:
            pivot, angle = poses[name]
            rotated = add(pivot, rotate_z(sub(point, model.bones[name][1]), angle))
            output = add(output, mul(rotated, weight))
        result.append(output)
    return result


def render_view(model, size, yaw, angles, expression=None, *, palette=rgb, viewport=None,
                surface_texture=None):
    width, height = size
    pixels = bytearray()
    for y in range(height):
        shade = y / height
        row = bytearray()
        for x in range(width):
            center = max(0, 1 - abs(x / width - .5) * 2)
            floor = max(0, 1 - ((x / width - .5) / .25)**2 - ((y / height - .929) / .014)**2)
            row.extend(int(v - 12 * shade + 5 * center - 19 * floor) for v in (249, 240, 237))
        pixels.extend(row)
    depth = [-math.inf] * (width * height)
    scale, baseline = viewport or (height * .573, height * .926)
    sine, cosine = math.sin(yaw), math.cos(yaw)
    light = unit((-.39, .62, .73))

    def project(point):
        x, y, z = point
        return width * .50 + scale * (x * cosine - z * sine), baseline - scale * y, (
            x * sine + z * cosine)

    for name, material, points, faces, weights, morphs in model.parts:
        if isinstance(expression, dict):
            for name, amount in expression.items():
                if name in morphs and amount:
                    points = [add(point, mul(delta, amount))
                              for point, delta in zip(points, morphs[name])]
        elif expression in morphs:
            points = [add(point, delta) for point, delta in zip(points, morphs[expression])]
        points = pose_vertices(model, points, weights, angles)
        normals = vertex_normals(points, faces)
        shades = [.59 + .41 * max(0, dot(
            (x * cosine - z * sine, y, x * sine + z * cosine), light)) for x, y, z in normals]
        screen = [project(point) for point in points]
        color = palette(material)
        texture = surface_texture.get(name) if surface_texture else None
        for a, b, c in faces:
            ax, ay, az = screen[a]
            bx, by, bz = screen[b]
            cx, cy, cz = screen[c]
            area = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(area) < 1e-7:
                continue
            for yy in range(max(0, math.floor(min(ay, by, cy))),
                            min(height - 1, math.ceil(max(ay, by, cy))) + 1):
                for xx in range(max(0, math.floor(min(ax, bx, cx))),
                                min(width - 1, math.ceil(max(ax, bx, cx))) + 1):
                    wa = ((by - cy) * (xx + .5 - cx) + (cx - bx) * (yy + .5 - cy)) / area
                    wb = ((cy - ay) * (xx + .5 - cx) + (ax - cx) * (yy + .5 - cy)) / area
                    wc = 1 - wa - wb
                    if min(wa, wb, wc) < -1e-6:
                        continue
                    z = wa * az + wb * bz + wc * cz
                    index = yy * width + xx
                    if z <= depth[index]:
                        continue
                    depth[index] = z
                    shade = wa * shades[a] + wb * shades[b] + wc * shades[c]
                    sampled = texture(a, b, c, wa, wb, wc) if texture else color
                    pixels[3 * index:3 * index + 3] = bytes(int(channel * shade) for channel in sampled)
    return pixels


def png_bytes(width, height, rgb_bytes):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data)))
    stride = width * 3
    rows = b"".join(b"\0" + rgb_bytes[i:i + stride] for i in range(0, len(rgb_bytes), stride))
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def write_png(path, width, height, rgb_bytes):
    path.write_bytes(png_bytes(width, height, rgb_bytes))


def preview(path, model):
    panel_width, height, gap = 282, 520, 8
    rest = {"rightUpperArm": 66, "leftUpperArm": -66}
    wave = {**rest, "rightUpperArm": 22, "rightLowerArm": -102, "rightHand": 6}
    panels = [
        render_view(model, (panel_width, height), 0, rest),
        render_view(model, (panel_width, height), -math.pi / 2, rest),
        render_view(model, (panel_width, height), math.pi, rest),
        render_view(model, (panel_width, height), -.36, wave, "happy"),
    ]
    stride = panel_width * 3
    divider = bytes((232, 221, 222)) * gap
    combined = b"".join(divider.join(pixels[y * stride:(y + 1) * stride] for pixels in panels)
                        for y in range(height))
    write_png(path, panel_width * len(panels) + gap * (len(panels) - 1), height, combined)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model = make_model()
    VrmWriter().save(args.output_dir / "koyomi-vr-v01.vrm", model)
    if args.preview:
        preview(args.output_dir / "koyomi-vr-v01-preview.png", model)
    print(f"{len(model.bones)} bones, {len(model.parts)} meshes, "
          f"{sum(len(part[3]) for part in model.parts)} triangles")


if __name__ == "__main__":
    main()
