"""Build Koyomi's VRM with textured cardigan trim and patch pockets."""

import argparse
import math
from bisect import bisect_right
from pathlib import Path

import build_head_study as head
import build_pc_study as pc
import build_vrm as base


VERSION = "v02-alpha05"
SIZE = 256
GUTTER = 2
TILES = {
    "hem": (72, 4, 176, 52),
    "cuff": (72, 64, 128, 52),
    "pocket": (4, 72, 60, 80),
    "neckline": (72, 124, 128, 52),
}
POCKET_COLUMNS = 9
POCKET_ROWS = 5


def fit_pockets(model):
    cardigan = next(part for part in model.parts if part[0] == "Coral cardigan")
    # Read the torso surface and ring weights from the generated cardigan.
    heights = [point[1] for point in cardigan[2][::48]]
    bones = [weight[0][0] for weight in cardigan[4][::48]]
    triangles = [tuple(cardigan[2][i] for i in face) for face in cardigan[3]]

    for index, (name, material, _, _, _, morphs) in enumerate(model.parts):
        if not name.startswith("Patch pocket "):
            continue
        center = -.073 if name.endswith(" R") else .073
        points, weights = [], []
        for row in range(POCKET_ROWS):
            v = row / (POCKET_ROWS - 1)
            for column in range(POCKET_COLUMNS):
                # Match the wider opening and slightly rounded bottom in the reference.
                u = column / (POCKET_COLUMNS - 1) * 2 - 1
                x = center + u * (.031 - .005 * v)
                y = .879 - .055 * v + .004 * v * u * u
                ring = bisect_right(heights, y) - 1
                low, high = bones[ring:ring + 2]
                t = (y - heights[ring]) / (heights[ring + 1] - heights[ring])
                z = front_depth(triangles, x, y) + .0035
                points.append((x, y, z))
                weights.append([(low, 1)] if low == high else [(low, 1 - t), (high, t)])
        faces = base.grid_faces(POCKET_ROWS, POCKET_COLUMNS)
        model.parts[index] = name, material, points, faces, weights, morphs


def front_depth(triangles, x, y):
    depths = []
    for a, b, c in triangles:
        ac_x, ac_y = a[0] - c[0], a[1] - c[1]
        bc_x, bc_y = b[0] - c[0], b[1] - c[1]
        determinant = ac_x * bc_y - ac_y * bc_x
        if abs(determinant) < 1e-10:
            continue
        u = ((x - c[0]) * bc_y - (y - c[1]) * bc_x) / determinant
        v = (ac_x * (y - c[1]) - ac_y * (x - c[0])) / determinant
        w = 1 - u - v
        if min(u, v, w) >= -1e-8:
            depths.append(u * a[2] + v * b[2] + w * c[2])
    return max(depths)


def tile_coordinates(name):
    if name.startswith("Patch pocket "):
        return "pocket", [(column / (POCKET_COLUMNS - 1), row / (POCKET_ROWS - 1))
                          for row in range(POCKET_ROWS) for column in range(POCKET_COLUMNS)]
    if name == "Knit hem":
        tile, rows, columns = "hem", 3, 64
    elif name.endswith(" ribbed cuff"):
        tile, rows, columns = "cuff", 3, 24
    elif name.startswith("V-neck knit "):
        tile, rows, columns = "neckline", 4, 12
    else:
        return None, []
    # Mirror at the two sides of each closed ring. No UV discontinuity crosses a triangle.
    return tile, [(2 * min(column, columns - column) / columns, row / (rows - 1))
                  for row in range(rows) for column in range(columns)]


def tile_color(tile, u, v):
    if tile == "pocket":
        color = (224, 116, 110)
        edge = min(u, 1 - u, 1 - v)
        if v < .21:
            color = (231, 124, 118)
            if v < .042 or .167 < v < .192:
                return (163, 71, 69)
            if .055 < v < .151 and (u * 11) % 1 < .13:
                return (185, 83, 77)
        elif .032 < edge < .057 and ((v if min(u, 1 - u) < .07 else u) * 20) % 1 < .66:
            return (163, 71, 69)
        return color

    count = {"hem": 22, "cuff": 8, "neckline": 14}[tile]
    across = v if tile == "neckline" else u
    depth = (1 - math.cos(math.tau * across * count)) / 2
    if tile != "neckline" and (v < .055 or v > .945):
        depth = .72
    return tuple(round(light + (shadow - light) * depth)
                 for light, shadow in zip((230, 123, 117), (175, 79, 75)))


def atlas_tile_uv(tile, coords):
    x, y, width, height = TILES[tile]
    return [((x + GUTTER + .5 + u * (width - 2 * GUTTER - 1)) / SIZE,
             (y + GUTTER + .5 + v * (height - 2 * GUTTER - 1)) / SIZE) for u, v in coords]


def make_atlas(groups):
    swatches = list(dict.fromkeys(pc.atlas_colors(group, part[1])
                                 for group, parts in groups.items() for part in parts))
    assert len(swatches) <= pc.ATLAS_GRID ** 2
    base_pixels = bytearray(SIZE * SIZE * 3)
    shade_pixels = bytearray(len(base_pixels))
    swatch_uv = {}
    for i, pair in enumerate(swatches):
        x, y = (i % pc.ATLAS_GRID) * pc.SWATCH, (i // pc.ATLAS_GRID) * pc.SWATCH
        swatch_uv[pair] = (x + pc.SWATCH / 2) / SIZE, (y + pc.SWATCH / 2) / SIZE
        for pixels, color in zip((base_pixels, shade_pixels), pair, strict=True):
            for row in range(y, y + pc.SWATCH):
                offset = 3 * (row * SIZE + x)
                pixels[offset:offset + 3 * pc.SWATCH] = bytes(color) * pc.SWATCH

    for tile, (x, y, width, height) in TILES.items():
        for row in range(height):
            v = min(1, max(0, (row - GUTTER) / (height - 2 * GUTTER - 1)))
            for column in range(width):
                u = min(1, max(0, (column - GUTTER) / (width - 2 * GUTTER - 1)))
                offset = 3 * ((y + row) * SIZE + x + column)
                base_pixels[offset:offset + 3] = bytes(tile_color(tile, u, v))

    layout = {}
    for group, parts in groups.items():
        coords = []
        for name, material, points, *_ in parts:
            tile, local = tile_coordinates(name)
            if tile:
                assert len(local) == len(points), name
                coords.extend(atlas_tile_uv(tile, local))
            else:
                coords.extend([swatch_uv[pc.atlas_colors(group, material)]] * len(points))
        layout[group] = coords
    images = [(name, base.png_bytes(SIZE, SIZE, pixels))
              for name, pixels in (("Base colors and cardigan trim", base_pixels),
                                   ("MToon shade colors", shade_pixels))]
    return (images, layout), base_pixels


def preview_textures(model, pixels):
    # Sample the same atlas texels used by the exported meshes.
    textures = {}
    for name, _, _, _, _, _ in model.parts:
        tile, local = tile_coordinates(name)
        if not tile:
            continue
        coords = atlas_tile_uv(tile, local)

        def sample(a, b, c, wa, wb, wc, coords=coords):
            x = int(SIZE * (wa * coords[a][0] + wb * coords[b][0] + wc * coords[c][0]))
            y = int(SIZE * (wa * coords[a][1] + wb * coords[b][1] + wc * coords[c][1]))
            offset = 3 * (y * SIZE + x)
            return pixels[offset:offset + 3]

        textures[name] = sample
    return textures


def preview(path, model, pixels):
    textures = preview_textures(model, pixels)
    size = (320, 335)
    pose = {"rightUpperArm": 61, "leftUpperArm": -61}
    def palette(material):
        return pc.lit_color("Head" if material == "nose glint" else "Body", material)

    panels = [base.render_view(model, size, angle, pose, palette=palette,
                               viewport=(700, 846), surface_texture=textures)
              for angle in (0, -.55)]
    close_up = base.Model()
    close_up.bones = model.bones
    for name, material, points, faces, weights, morphs in model.parts:
        if name in {"right sleeve", "right ribbed cuff", "right palm", "right thumb"}:
            centered = [(x + .472, y, z) for x, y, z in points]
            close_up.surface(name, material, centered, faces, weights, morphs)
    cuff_width = 205
    panels.append(base.render_view(close_up, (cuff_width, size[1]), 0, {}, palette=palette,
                                   viewport=(1390, 1750), surface_texture=textures))
    strides = (size[0] * 3, size[0] * 3, cuff_width * 3)
    data = b"".join(panel[y * stride:(y + 1) * stride] for y in range(size[1])
                    for panel, stride in zip(panels, strides, strict=True))
    base.write_png(path, sum(strides) // 3, size[1], data)


def make_clothing():
    model, chains = pc.make_study()
    pc.refine_parts(model)
    fit_pockets(model)
    return model, chains


def save_model(path, model, chains, *, version, generator):
    groups = pc.group_parts(model)
    layout, base_pixels = make_atlas(groups)
    packed = base.Model()
    packed.bones = model.bones
    for name, parts in groups.items():
        pc.merge_group(packed, name, parts)
    writer = base.VrmWriter()
    writer.save(path, packed, color=lambda _: (255, 255, 255),
                configure=lambda doc, ids: pc.configure(
                    doc, ids, chains, writer, layout, version=version,
                    generator=generator, filter_mode=9729))
    return base_pixels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=head.ROOT)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model, chains = make_clothing()
    stem = f"koyomi-vr-{VERSION}"
    base_pixels = save_model(args.output_dir / f"{stem}.vrm", model, chains,
                             version=VERSION, generator="build_clothing_study.py")
    if args.preview:
        preview(args.output_dir / f"{stem}-clothing-preview.png", model, base_pixels)


if __name__ == "__main__":
    main()
