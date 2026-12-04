import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import zlib

import bpy
import numpy as np


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def encode_png(pixels):
    height, width, _ = pixels.shape
    rows = b"".join(b"\x00" + row.tobytes() for row in pixels)
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(rows, 7)) + chunk(b"IEND", b""))


def color_socks(rgb, alpha):
    tone = rgb.mean(axis=2)
    mask = (np.ptp(rgb, axis=2) < 15) & (tone > 45) & (tone < 165) & (alpha > 0)
    rgb[mask] = [43, 48, 73] + .35 * (tone[mask, None] - 126)


def color_skirt(rgb, _alpha):
    height = len(rgb)
    first, last = round(height * .855), round(height * .951)
    blend = np.linspace(0, 1, last - first + 1)[:, None, None]
    rgb[first:last + 1] = rgb[first] * (1 - blend) + rgb[last] * blend
    rgb[:] = [39, 43, 68] + .85 * (rgb.mean(axis=2)[..., None] - 62)


def color_ribbon(rgb, _alpha):
    height, width = rgb.shape[:2]
    y, x = np.mgrid[0:1:complex(height), 0:1:complex(width)]
    curve = .34 + .12 * np.cos((y - .42) * 8)
    fold = np.exp(-(x - curve)**2/.0013) + np.exp(-(1 - x - curve)**2/.0013)
    tint = 8 * np.sin(y * 9 + x * 2) - 15 * np.minimum(1, fold)
    darkness = np.clip((85-rgb.mean(axis=2))/65, 0, 1)
    rgb[:] = [13, 91, 106] + tint[..., None] - darkness[..., None] * [8, 49, 55]


def build(source, output):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "bf942a00a57cb6194341996e6e508d1c7f322a7f336c2f048710e77c62c4d329":
        raise ValueError("Expected the exact Nagi v01-alpha01 export")
    size, = struct.unpack_from("<I", raw, 12)
    doc = json.loads(raw[20:20+size])
    binary = bytearray(raw[28+size:])
    doc["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha02"

    def array(index, dtype, columns):
        acc = doc["accessors"][index]
        view = doc["bufferViews"][acc["bufferView"]]
        offset = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        dtype = np.dtype(dtype)
        return np.ndarray((acc["count"], columns), dtype, binary, offset,
                          (view.get("byteStride", dtype.itemsize * columns), dtype.itemsize))

    top = next(p for m in doc["meshes"] for p in m["primitives"] if p["material"] == 8)
    index = top["indices"]
    ids = np.unique(array(index, {5123:"<u2",5125:"<u4"}[doc["accessors"][index]["componentType"]], 1))
    index = top["attributes"]["POSITION"]
    points = array(index, "<f4", 3)
    hem = points[ids].copy()
    # Compress the lower blouse and taper its edge inside the skirt waistband.
    depth = np.maximum(1.18 - hem[:, 1], 0)
    amount = np.minimum(depth / .3215, 1)
    hem[:, 1] += .73 * depth
    hem[:, 0] *= 1 - .48 * amount
    hem[:, 2] *= 1 - .55 * amount
    points[ids] = hem
    doc["accessors"][index]["min"] = points.min(axis=0).tolist()
    doc["accessors"][index]["max"] = points.max(axis=0).tolist()
    del points

    with tempfile.TemporaryDirectory() as temp:
        for index, recolor in ((7,color_socks),(9,color_skirt),(12,color_ribbon)):
            material = doc["materials"][index]
            tex = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            photo = doc["images"][doc["textures"][tex]["source"]]
            view = doc["bufferViews"][photo["bufferView"]]
            start = view.get("byteOffset", 0)
            path = Path(temp, f"{index}.png")
            path.write_bytes(binary[start:start + view["byteLength"]])
            image = bpy.data.images.load(str(path))
            image.colorspace_settings.name = "Non-Color"
            width, height = image.size
            flat = np.empty(width*height*4, dtype=np.float32)
            image.pixels.foreach_get(flat)
            rgba = flat.reshape(height,width,4)[::-1].copy() * 255
            recolor(rgba[..., :3], rgba[..., 3])
            png = encode_png(np.rint(np.clip(rgba, 0, 255)).astype(np.uint8))
            bpy.data.images.remove(image)
            binary.extend(b"\0" * (-len(binary) % 4))
            view.update(byteOffset=len(binary), byteLength=len(png))
            binary.extend(png)

    binary.extend(b"\0" * (-len(binary) % 4))
    doc["buffers"][0]["byteLength"] = len(binary)
    encoded = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    encoded += b" " * (-len(encoded) % 4)
    output.write_bytes(struct.pack("<4sII", b"glTF", 2, 28+len(encoded)+len(binary))
                       + struct.pack("<I4s",len(encoded),b"JSON") + encoded
                       + struct.pack("<I4s",len(binary),b"BIN\0") + binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--")+1:]))
