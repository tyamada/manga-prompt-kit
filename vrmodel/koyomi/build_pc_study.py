"""Build the textured PC development version of Koyomi's VRM 1.0 avatar."""

import argparse
import math
from collections import defaultdict
from pathlib import Path

import build_head_study as head
import build_skirt_study as skirt
import build_v02 as previous
import build_vrm as base


VERSION = "v02-alpha04"
ATLAS_GRID = 8
SWATCH = 8
FINGERS = ("Index", "Middle", "Ring", "Little")
COLOR_UPDATES = {"blush": "#f4b5a7", "cardigan": "#ed817c"}


def lit_color(group, material):
    if material in COLOR_UPDATES:
        return head.channels(COLOR_UPDATES[material])
    return head.preview_color(material) if group == "Head" else base.rgb(material)


def refine_lashes(points, morphs):
    # Widen the line towards the outer third and taper both corners.
    def shape(point, index):
        x, y, z = point
        t = (index // 2) / (len(points) // 2 - 1)
        if points[0][0] > 0:
            t = 1 - t
        thickness = .00085 * math.sin(math.pi * t) * (1.4 - .7 * t) - .00052
        dy = thickness * (1 if index % 2 == 0 else -1)
        return x, y + dy, z + base.face_z(x, y + dy) - base.face_z(x, y)

    moved = [shape(point, i) for i, point in enumerate(points)]
    targets = {name: [base.sub(shape(base.add(point, delta), i), moved[i])
                      for i, (point, delta) in enumerate(zip(points, deltas, strict=True))]
               for name, deltas in morphs.items()}
    return moved, targets


def refine_parts(model):
    for index, (name, material, points, faces, weights, morphs) in enumerate(model.parts):
        if name.startswith("Lashes "):
            points, morphs = refine_lashes(points, morphs)
        elif name in {"Coral button", "Coral button rim"}:
            # Keep the original silhouette and remove redundant rings on the buttons.
            selected = [ring * 24 + angle for ring in (0, 3, 6, 9, 12)
                        for angle in range(0, 24, 2)]
            points = [points[i] for i in selected]
            weights = [weights[i] for i in selected]
            faces = base.grid_faces(5, 12, wrap=True)
            faces += [(0, i, i + 1) for i in range(1, 11)]
            faces += [(48, 49 + i, 48 + i) for i in range(1, 11)]
        elif name.split()[-1] in FINGERS:
            side, finger = name.split()
            hand = side + "Hand"
            proximal, intermediate, distal = (side + finger + joint
                                              for joint in ("Proximal", "Intermediate", "Distal"))
            rings = [[(hand, .8), (proximal, .2)], [(hand, .15), (proximal, .85)],
                     [(proximal, .35), (intermediate, .65)],
                     [(intermediate, .12), (distal, .88)], [(distal, 1)]]
            weights = [ring for ring in rings for _ in range(len(points) // len(rings))]
        model.parts[index] = name, material, points, faces, weights, morphs


def merge_group(model, name, parts):
    keys = dict.fromkeys(key for part in parts for key in part[5])
    points, faces, weights, colors = [], [], [], []
    targets = {key: [] for key in keys}
    for _, color, vertices, triangles, skin, morphs in parts:
        start = len(points)
        points.extend(vertices)
        weights.extend(skin)
        colors.extend([color] * len(vertices))
        faces.extend(tuple(start + i for i in triangle) for triangle in triangles)
        for key, deltas in targets.items():
            deltas.extend(morphs.get(key, [(0, 0, 0)] * len(vertices)))
    model.surface(name, name, points, faces, weights, targets)
    return colors


def atlas_colors(group, material):
    lit = lit_color(group, material)
    if group == "Head" and material in head.HEAD_MATERIALS:
        shade = head.channels(head.HEAD_MATERIALS[material][1])
    else:
        shade = lit
    return lit, shade


def atlas_image(palette):
    size = ATLAS_GRID * SWATCH
    padded = [*palette, *([(0, 0, 0)] * (ATLAS_GRID ** 2 - len(palette)))]
    pixels = b"".join(b"".join(bytes(padded[row * ATLAS_GRID + column]) * SWATCH
                               for column in range(ATLAS_GRID)) * SWATCH
                      for row in range(ATLAS_GRID))
    return base.png_bytes(size, size, pixels)


def add_image(document, writer, name, png):
    offset = len(writer.binary)
    writer.binary.extend(png)
    writer.binary.extend(b"\0" * (-len(writer.binary) % 4))
    writer.views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(png)})
    index = len(document["images"])
    document["images"].append({"name": name, "mimeType": "image/png",
                               "bufferView": len(writer.views) - 1})
    document["textures"].append({"sampler": 0, "source": index})


def palette_layout(colors_by_group):
    swatches = list(dict.fromkeys(atlas_colors(group, color)
                                 for group, colors in colors_by_group.items() for color in colors))
    if len(swatches) > ATLAS_GRID ** 2:
        raise ValueError("The palette does not fit the texture atlas")
    uv = {swatch: ((i % ATLAS_GRID + .5) / ATLAS_GRID, (i // ATLAS_GRID + .5) / ATLAS_GRID)
          for i, swatch in enumerate(swatches)}
    images = [(name, atlas_image([swatch[i] for swatch in swatches]))
              for i, name in enumerate(("Base palette", "Shade palette"))]
    coords = {group: [uv[atlas_colors(group, color)] for color in colors]
              for group, colors in colors_by_group.items()}
    return images, coords


def configure(document, indices, chains, writer, layout, *, version=VERSION,
              generator="build_pc_study.py", filter_mode=9728):
    previous.configure_vrm(document, indices, chains)
    document["asset"]["generator"] = generator
    document["extensions"]["VRMC_vrm"]["meta"]["version"] = version
    for annotation in document["extensions"]["VRMC_vrm"]["firstPerson"]["meshAnnotations"]:
        if document["nodes"][annotation["node"]]["name"] == "Head":
            annotation["type"] = "thirdPersonOnly"

    images, coords = layout
    document["images"], document["textures"] = [], []
    document["samplers"] = [{"magFilter": filter_mode, "minFilter": filter_mode,
                             "wrapS": 33071, "wrapT": 33071}]
    for name, image in images:
        add_image(document, writer, name, image)

    for mesh in document["meshes"]:
        group = mesh["name"]
        primitive = mesh["primitives"][0]
        primitive["attributes"]["TEXCOORD_0"] = writer.accessor(coords[group], "f", "VEC2", target=34962)
        mat = document["materials"][primitive["material"]]
        mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": 0}
        if group == "Head":
            mat["extensions"] = {"VRMC_materials_mtoon": {
                "specVersion": "1.0", "shadeMultiplyTexture": {"index": 1},
                "shadingShiftFactor": .16, "shadingToonyFactor": .76, "outlineWidthMode": "none",
            }}
    document["extensionsUsed"].append("VRMC_materials_mtoon")
    document["buffers"][0]["byteLength"] = len(writer.binary)


def make_study():
    model, chains = head.make_model()
    head.sculpt_head(model)
    skirt.adjust_skirt(model)
    return model, chains


def group_parts(model):
    groups = defaultdict(list)
    head_parts = head.head_mesh_names(model)
    for part in model.parts:
        groups["Head" if part[0] in head_parts else "Body"].append(part)
    return groups


def preview(path, before, after):
    size = (240, 235)
    stride = size[0] * 3
    views = (0, -.72, .72)
    rows = []
    for model, palette in ((before, head.preview_color),
                           (after, lambda material: lit_color("Head", material))):
        rows.append([base.render_view(model, size, yaw, {}, palette=palette, viewport=(590, 910))
                     for yaw in views])
    pixels = b"".join(panel[y * stride:(y + 1) * stride]
                      for row in rows for y in range(size[1]) for panel in row)
    base.write_png(path, size[0] * len(views), size[1] * len(rows), pixels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=head.ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model, chains = make_study()
    if args.preview:
        before, _ = make_study()
    refine_parts(model)

    stem = f"koyomi-vr-{VERSION}"
    if args.preview:
        preview(args.output_dir / f"{stem}-face-comparison.png", before, model)
    packed = base.Model()
    packed.bones = model.bones
    colors_by_group = {name: merge_group(packed, name, parts)
                       for name, parts in group_parts(model).items()}
    writer = base.VrmWriter()
    writer.save(args.output_dir / f"{stem}.vrm", packed, color=lambda _: (255, 255, 255),
                configure=lambda doc, ids: configure(doc, ids, chains, writer,
                                                     palette_layout(colors_by_group)))


if __name__ == "__main__":
    main()
